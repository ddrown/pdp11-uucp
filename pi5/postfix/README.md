These files go into /etc/postfix and they configure postfix with the following changes from the default:

* uucp transport is enabled (master.cf)
* considers email sent to "@pi5.lan" to be delivered locally (main.cf)
* accepts email to "@uucp.example.com" (main.cf) and delivers it via uucp node pdp11 (transport)
* sends outbound mail via mail.example.com's submission port, requiring starttls, and authenticating with a username and password (main.cf)

reference: https://www.postfix.org/UUCP_README.html
