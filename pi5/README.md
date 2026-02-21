In this example, the pi5 handles:

* Running the PDP11 emulator
* Running the "modem" emulator that allows the PDP11's UUCP software to connect to the pi5's UUCP software
* postfix speaking SMTP to the internet and UUCP locally
* FRP to allow a cloud server to reach the local postfix even if the pi5 doesn't have a static IP address

The following debian packages should be installed: postfix, uucp

I recommend disabling the uucp TCP port since we aren't using it: `sudo systemctl disable --now uucp.socket`

To see the messages/commands queued in UUCP:
```
pi5:~ $ uustat -a
pdp11.NG5JvzVAFipJ pdp11 uucp 02-18 01:23 Executing rmail test@uucp.example.com (sending 376 bytes)
pdp11.NTKdNZSAFk2B pdp11 uucp 02-18 14:28 Executing rmail test@uucp.example.com (sending 5492 bytes)
pdp11.NTMyf4YAFk2x pdp11 uucp 02-18 14:30 Executing rmail test2@uucp.example.com (sending 1257 bytes)
```

To see the last poll per UUCP node:
```
pi5:~ $ uustat -m
pdp11          02-19 01:40 Conversation complete
```

UUCP log files are in /var/log/uucp/Log, and debug logging is in /var/log/uucp/Debug
