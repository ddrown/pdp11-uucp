This emulates a modem for the PDP11. It responds to any "AT" commands other than "ATDT" with "OK", and when it receives "ATDT", it spawns uucico locally.

pdp11-modem.py goes to /usr/local/bin and pdp11-modem.service goes to /etc/systemd/system/

After copying files into the right place, run:
```
sudo chmod 755 /usr/local/bin/pdp11-modem.py
sudo systemctl daemon-reload
sudo systemctl enable --now pdp11-modem.service
```

To watch the logs from this service, use `journalctl -fu pdp11-modem.service`