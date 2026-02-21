FRP (https://github.com/fatedier/frp) is a reverse proxy, that allows the cloud
SMTP server to relay mail to the pi5 without the pi5 needing a static IP
address. Alternatively, this could also be setup as a VPN from the pi5 to the
cloud server.

You'll need to setup a certificate authority for FRP (put the x509 cert in
ca.crt), and generate a client x509 certificate for the pi5 to use to
authenticate (put it in the files client.crt+client.key).
