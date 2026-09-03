#!/usr/bin/env python3

# Inspired by https://github.com/DoctorWkt/4bsd-uucp/blob/4.3BSD/tcpdial.pl
# Connects to the emulated serial port and waits for ATDT commands
# When it gets one, it spawns a uucico process and connects the two together.

import socket
import select
import sys
import argparse
import logging
import re
import subprocess
import pwd
import os
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

# Real Hayes modems drop back into command mode when the DTE sends a
# "+++" escape bracketed by at least this much silence on either side,
# without touching DTR/carrier. Since UUCP's transfer protocol is 8-bit
# clean binary data, a naive "b'+++' in data" substring check would
# misfire on ordinary file contents -- the silence requirement is what
# tells a real escape apart from three '+' bytes that happen to fly by.
ESCAPE_GUARD_SECONDS = 1.0
PLUS = ord('+')

def usage():
  print(f"Usage: {sys.argv[0]} [-d] -p port")
  sys.exit(1)

class EscapeDetector:
  """Tracks the +++ escape sequence in bytes arriving from the DTE side."""

  def __init__(self):
    self.plus_count = 0
    self.last_byte_time = 0.0
    self.pending_since = None

  def feed(self, data):
    """Process a chunk just received from the DTE. Returns the bytes
    that should be passed through as ordinary data -- which includes any
    '+' run that turned out not to be a real escape (broken by more
    data before the trailing silence elapsed, or more than 3 in a row)."""
    now = time.monotonic()
    out = bytearray()
    for b in data:
      gap = now - self.last_byte_time
      if b == PLUS and (self.plus_count > 0 or gap >= ESCAPE_GUARD_SECONDS):
        self.plus_count += 1
        if self.plus_count > 3:
          out += b'+' * self.plus_count
          self.plus_count = 0
      else:
        if self.plus_count:
          out += b'+' * self.plus_count
          self.plus_count = 0
        out.append(b)
      self.last_byte_time = now
    self.pending_since = now if self.plus_count == 3 else None
    return bytes(out)

  def check_timeout(self):
    """Call after a select() timeout with no new data. Returns True the
    first time a pending +++ run has been silent long enough to confirm
    the escape."""
    if self.pending_since is not None and time.monotonic() - self.pending_since >= ESCAPE_GUARD_SECONDS:
      self.plus_count = 0
      self.pending_since = None
      return True
    return False

class CallComplete(Exception):
  """The local uucico's side of the call ended, on its own or via ATH.
  port1 -- the PDP11's line to its "modem" -- stays up either way; a real
  modem doesn't drop its serial connection to the DTE just because a
  phone call ended."""
  def __init__(self, notify=True):
    # notify=False when the DTE already got an explicit response (ATH ->
    # OK) and doesn't need an unsolicited NO CARRIER on top of that.
    self.notify = notify

class LineLost(Exception):
  """port1 itself (the connection to SimH) died. Unlike CallComplete,
  this means the "modem cable" itself is gone and needs reconnecting."""

def copyloop(port1, uucico):
  """Relay one call between port1 (the PDP11's line, via SimH) and a
  local uucico process. Returns True if port1 is still good for another
  call, False if it needs to be torn down and reconnected."""
  port2_in = uucico.stdin
  port2_out = uucico.stdout
  sockets = [port1, port2_out]
  mode = "data"
  escape = EscapeDetector()
  command_buf = b""

  try:
    while True:
      # uucico may have exited without closing our end of its stdout
      # pipe, e.g. because it forked off uuxqt to run the queued rmail
      # command and that child inherited the fd. Pipe EOF alone can't be
      # trusted to signal "call is over", so also poll the process
      # itself and treat its exit as a hangup even if the pipe still
      # looks open.
      if uucico.poll() is not None:
        logging.info("uucico exited, call complete")
        raise CallComplete

      timeout = 0.2 if escape.pending_since is not None else 1.0
      readable, _, _ = select.select(sockets, [], [], timeout)

      if not readable:
        if mode == "data" and escape.check_timeout():
          logging.info("Got +++ escape, entering command mode")
          mode = "command"
          port1.sendall(b'\r\nOK\r\n')
        continue

      for s in readable:
        if s is port1:
          data = port1.recv(1024)
          if not data:
            logging.info("Lost connection to SimH")
            raise LineLost
          if mode == "data":
            passthrough = escape.feed(data)
            if passthrough:
              try:
                port2_in.write(passthrough)
              except OSError:
                # uucico's stdin pipe broke -- that's a dead local call,
                # not a dead line to the PDP11.
                logging.info("uucico's stdin closed, call complete")
                raise CallComplete
          else:
            # In command mode: parse AT commands instead of relaying
            # bytes into uucico. What matters here is ATH (hang up);
            # anything else just gets a generic OK, same as get_dial_command.
            command_buf += bytes([b & 0x7F for b in data])
            while b'\r' in command_buf:
              line, _, command_buf = command_buf.partition(b'\r')
              cmd = line.strip().upper()
              if cmd.startswith(b'ATH'):
                logging.info("Got ATH, hanging up")
                port1.sendall(b'\r\nOK\r\n')
                raise CallComplete(notify=False)
              elif cmd.startswith(b'ATO'):
                logging.info("Got ATO, resuming data mode")
                mode = "data"
                port1.sendall(b'\r\nCONNECT\r\n')
              elif cmd:
                port1.sendall(b'\r\nOK\r\n')
        else:
          data = port2_out.read(1024)
          if not data:
            logging.info("uucico's stdout closed, call complete")
            raise CallComplete
          if mode == "data":
            port1.sendall(data)
          # else: discard leftover uucico output while in command mode
  except CallComplete as cc:
    uucico.terminate()
    port2_in.close()
    port2_out.close()
    if cc.notify:
      try:
        port1.sendall(b'\r\nNO CARRIER\r\n')
      except OSError:
        pass
    return True
  except (LineLost, OSError) as e:
    if not isinstance(e, LineLost):
      logging.error("Error during copy", exc_info=e)
    uucico.terminate()
    port2_in.close()
    port2_out.close()
    port1.close()
    return False

def get_dial_command(port, debug=False):
  data = b""
  logging.info("Waiting to get dial command from local SimH")
  while True:
    try:
      newdata = port.recv(1024)
      if not newdata:
        logging.info("Lost local connection waiting for dial command")
        port.close()
        return False

      # Drop any high bits to get plain ASCII
      newdata = bytes([b & 0x7F for b in newdata])

      data += newdata
      if debug:
        sys.stderr.write(newdata.decode(errors='replace'))
        sys.stderr.flush()

      # Process each \r-terminated command separately, so a burst of
      # several AT commands arriving in one read (e.g. "+++ATZ\rATH\r",
      # or "ATZ\rATV1E0H\rATDT<number>\r") gets an OK per line instead
      # of a single OK for the whole batch -- or, worse, the dial line
      # being found first and the earlier commands never getting a
      # response at all.
      while b'\r' in data:
        line, _, data = data.partition(b'\r')
        cmd = line.strip().upper()
        m = re.search(br'ATD[A-Z](.+)', cmd)
        if m:
          desirednum = m.group(1).decode(errors='replace')
          logging.info(f"Trying to dial {desirednum}")
          return True
        elif b'AT' in cmd:
          port.sendall(b'OK\r\n')
    except Exception as e:
      logging.error("Error while waiting for dial command", exc_info=e)
      port.close()
      return False

def handle_dial_request(conn, debug=False):
    """Wait for a dial command and run one call to completion. Returns
    True if conn is still good for another call, False if it needs to be
    torn down and reconnected."""
    if not get_dial_command(conn, debug):
        return False
    # spawn uucico process
    with subprocess.Popen(["/usr/sbin/uucico", "-r0", "-l", "-D"], stdout=subprocess.PIPE, stdin=subprocess.PIPE, stderr=sys.stdout, bufsize=0) as uucico:
        conn.sendall(b'CONNECT\r\n')
        logging.info("Spawning uucico process")
        return copyloop(conn, uucico)

def serial_loop(port, debug):
    while True:
        conn = socket.create_connection(("localhost", port))
        logging.info("Connected to local SimH")
        # A real modem stays attached to the DTE across many calls -- it
        # only drops the serial line if the cable itself is unplugged.
        # Keep reusing this same conn for as long as handle_dial_request
        # says it's still good, and only reconnect when it says the line
        # itself died.
        while handle_dial_request(conn, debug):
            pass
        time.sleep(1)

def main():
    parser = argparse.ArgumentParser(description=f"{sys.argv[0]} - Hayes modem emulator for UUCP")
    parser.add_argument('-d', action='store_true', help='Enable debug output')
    parser.add_argument('-p', type=int, required=True, help='Local port that SimH is listening on')
    args = parser.parse_args()
    debug = args.d
    port = args.p
    if not port:
        usage()

    uucp_user = pwd.getpwnam("uucp")

    if os.getuid() != 0 and os.getuid() != uucp_user.pw_uid:
        logging.error("This program must be run as the root or uucp user")
        sys.exit(1)

    # Change user to uucp
    try:
        os.setgid(uucp_user.pw_gid)
        os.setuid(uucp_user.pw_uid)
    except Exception as e:
        logging.error("Failed to change user to uucp", exc_info=e)
        sys.exit(1)

    serial_loop(port, debug)

if __name__ == "__main__":
  main()
