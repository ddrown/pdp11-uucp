The cloud server acts as a SMTP relay for the configured domain. You should have a domain pointed to it via MX record.

* postfix is used to accept the email, and there's a list of destination email addresses allowed
* frp is used to relay the email from the cloud server to the pi5