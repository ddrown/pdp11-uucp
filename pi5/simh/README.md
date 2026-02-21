This is to configure simh's pdp11 emulator.

You'll need to build simh:
```
git clone https://github.com/simh/simh
cd simh
sudo apt install libedit-dev libpng-dev libsdl2-dev libpcap-dev libvdeplug-dev
make BIN/pdp11
mkdir ~/pdp11/
cp BIN/pdp11 ~/pdp11/
```

Get the 2.11 BSD image from https://github.com/chasecovello/211bsd-pidp11/ and
decompress it into the ~/pdp11/ directory. boot.ini goes in that directory as
well. You can run the emulator with `./pdp11 boot.ini`

It's setup to have 7 serial ports all listening on TCP port 4000, you can reach them with telnet.

The last serial port is setup on TCP port 1108, configured for the emulated modem to connect to it.
