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

def usage():
  print(f"Usage: {sys.argv[0]} [-d] -p port")
  sys.exit(1)

def copyloop(port1, port2_in, port2_out):
  sockets = [port1, port2_out]
  while True:
    readable, _, _ = select.select(sockets, [], [])
    for s in readable:
      try:
        if s is port1:
          data = s.recv(1024)
        else:
          data = s.read(1024)

        if not data:
          logging.info(f"eof on port {s}")
          raise ConnectionError

        if s is port1:
          port2_in.write(data)
        else:
          port1.sendall(data)
      except Exception as e:
        if isinstance(e, ConnectionError):
          logging.info("Connection closed, exiting")
        else:
          logging.error("Error during copy", exc_info=e)
        port1.close()
        port2_in.close()
        port2_out.close()
        return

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
      # Look for ATDT command
      if b'ATDT' in data or b'ATD' in data:
        m = re.search(br'ATD[A-Z](.+?)\r', data)
        if m:
          desirednum = m.group(1).decode(errors='replace')
          logging.info(f"Trying to dial {desirednum}")
          return True
      # Accept other AT commands, toss this data out
      if b'AT' in data and b'\r' in data:
        port.sendall(b'OK\r\n')
        data = b""
    except Exception as e:
      logging.error("Error while waiting for dial command", exc_info=e)
      port.close()
      return False

def handle_dial_request(conn, debug=False):
    if not get_dial_command(conn, debug):
        return
    # spawn uucico process
    with subprocess.Popen(["/usr/sbin/uucico", "-r0", "-l", "-D"], stdout=subprocess.PIPE, stdin=subprocess.PIPE, stderr=sys.stdout, bufsize=0) as uucico:
        conn.sendall(b'CONNECT\r\n')
        logging.info("Spawning uucico process")
        copyloop(conn, uucico.stdin, uucico.stdout)

def serial_loop(port, debug):
    while True:
        conn = socket.create_connection(("localhost", port))
        handle_dial_request(conn, debug)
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
