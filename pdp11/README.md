The pdp11 running 2.11BSD is handling:

* email is managed by sendmail
* default sendmail email gateway is via UUCP node "pi5"
* email can be read and sent with `/usr/ucb/Mail`

Put `pi5-uucp` in `/usr/sbin/` and run that script to connect the two UUCP nodes together.

Since the serial port tty07 is reserved for the modem, comment out the tty07 line in `/etc/ttys` and have init reload the file with `kill -HUP 1`

Change the hostname in `/etc/netstart`, I used `hostname=pdp11`

Add a hosts entry for your hostname in `/etc/hosts`, for example: `127.0.0.1 localhost pdp11`
