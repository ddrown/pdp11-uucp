This file goes into the directory `/usr/src/usr.sbin/sendmail/cf/`

You'll need to regenerate your sendmail configuration:
```
m4 pdp11.mc >/etc/sendmail.cf
sendmail -bz
```

Your outgoing mail addresses will be rewritten using rule 13, to test what that looks like you can use `sendmail -bt`:
```
# sendmail -bt
ADDRESS TEST MODE
Enter <ruleset> <address>
> 13 root
rewrite: ruleset  3   input: "root"
rewrite: ruleset  8   input: "root"
rewrite: ruleset  8 returns: "root"
rewrite: ruleset  3 returns: "root"
rewrite: ruleset 13   input: "root"
rewrite: ruleset  5   input: "root"
rewrite: ruleset  5 returns: "root"
rewrite: ruleset 13 returns: "root" "<" "@" "uucp" "." "example" "." "com" ">"
```

The logfiles for sendmail are in `/usr/spool/mqueue/syslog`

In case you need to recreate pdp11.mc: I started with the file uucpproto.mc and customized it. I also needed to customize the uucpm.m4 file.