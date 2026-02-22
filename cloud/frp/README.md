This runs FRP under the user `frp`. Create the user and the directory /home/frp. You'll also need a certificate authority.

* Generate a TLS certificate for your server using the hostname as the common name (ex: CN=cloudserver.example.com)
* Put `server.toml` in /home/frp/frp and change the passwords
* Put your certificate in /home/frp/frp/server.crt and key in /home/frp/frp/server.key
* Put your CA certificate in /home/frp/frp/ca.crt. Your clients certificates will be verified against this CA
* Your clients will also need to have the matching auth.token
* Compile or download the frps binary to `/home/frp/frps`
* Put `frps.service` in `/etc/systemd/system`
* `sudo systemctl daemon-reload` + `sudo systemctl enable --now frps.service`
* Logs are in `journalctl -fu frps.service`
* There's a web interface to view frps status at http://localhost:7500, you can use ssh to access it with `ssh -L 7500:localhost:7500 cloudserver.example.com`