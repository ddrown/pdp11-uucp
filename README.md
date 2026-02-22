# Retro UUCP email

Before email was sent between servers using SMTP, before the internet was widespread and always on, UUCP was used to handle sending email. This is a project to recreate a UUCP node running on emulated PDP-11 hardware (from the 1970s) that can send mail to the modern internet.

This goes through the setup details of the following devices:

* cloud - cloud server running postfix as a SMTP relay
* pi5 - home server running some form of debian/raspbian/ubuntu, this runs postfix, UUCP, and the pdp11 simulator
* pdp11 - emulated retro computer

Information on how to set this up was combined from a few different places:
* https://github.com/jwbrase/pdp11-tools/tree/master/howtos
* https://www.postfix.org/UUCP_README.html
* https://github.com/chasecovello/211bsd-pidp11/
* https://github.com/DoctorWkt/4bsd-uucp
* https://tldp.org/HOWTO/pdf/UUCP-HOWTO.pdf

Some background on what UUCP is and its history: https://hackaday.com/2025/01/16/forgotten-internet-uucp/