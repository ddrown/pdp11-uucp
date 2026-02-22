#
#  Sendmail
#  Copyright (c) 1983  Eric P. Allman
#  Berkeley, California
#
#  Copyright (c) 1983 Regents of the University of California.
#  All rights reserved.  The Berkeley software License Agreement
#  specifies the terms and conditions for redistribution.
#
#	@(#)uucpproto.mc	5.2 (Berkeley) 9/17/85
#
############################################################
############################################################
#####
#####		SENDMAIL CONFIGURATION FILE
#####
#####	Prototype for UUCP only sites.  Modify this
#####	file as appropriate for your configuration.
#####
############################################################
############################################################



############################################################
###	local info
############################################################

# domain
DDuucp.example.com
CDuucp.example.com

# official hostname
Dj$D

# UUCP name
DUpdp11

# default uucp gateway
DRpi5

include(base.m4)

include(zerobase.m4)

###############################################
###  Machine dependent part of rulset zero  ###
###############################################

R$*<@$=w.$=D>	$#local$:$1	Deliver Locally
R$*<@$=w>	$#local$:$1	Deliver Locally
R$*<@$D>	$#local$:$1	Deliver Locally

# rewrite user@dest.hop1.hop2.UUCP addresses
R$+<@$-.$+.UUCP>	$2!$1<@$3.UUCP>

# resolve names we can handle locally
#R<@$+.UUCP>:$+		$1!$2				to old format
R$+<@$+.UUCP>		$2!$1				to old format
R$-!$+			$#uucp$@$1$:$2			host!user
# default uucp gateway
R$+<@$R>	$#uucp$@$R$:$1
R$+<@$+.$+>	$#uucp$@$R$:$1@$2.$3

# everything else must be a local name
R$+			$#local$:$1			#local names

divert(10)
#
#  Sendmail
#  Copyright (c) 1983  Eric P. Allman
#  Berkeley, California
#
#  Copyright (c) 1983 Regents of the University of California.
#  All rights reserved.  The Berkeley software License Agreement
#  specifies the terms and conditions for redistribution.
#
#	@(#)uucpm.m4	5.4 (Berkeley) 8/2/85
#
divert(0)
############################################################
############################################################
#####
#####		UUCP Mailer specification
#####
############################################################
############################################################

ifdef(`m4COMPAT',, `include(compat.m4)')

Muucp,	P=/usr/bin/uux, F=DFMmhu, S=13, R=23, M=100000,
	A=uux - -r -z -a$f -gC $h!rmail ($u)

S13
R$+			$:$>5$1				convert to old style
R$=w!$+			$2				strip local name
R$*<@$=S>$*		$1<@$2.$A>$3			resolve abbreviations
R$*<@$=Z>$*		$1<@$2.$A>$3			resolve abbreviations
R$*<@$->$*		$1<@$2.ARPA>$3			resolve abbreviations
R$+<@$+>		$@$1<@$2>			keep existing domain
R$+			$:$1<@$D>			add domain
R$=w!$=R:$+		$:$1!$3				ucbvax!ucbvax:xxx

S23
R$+			$:$>5$1				convert to old style
R$*<@$=S>$*		$1<@$2.$A>$3			resolve abbreviations
R$*<@$=Z>$*		$1<@$2.$A>$3			resolve abbreviations
R$*<@$=w>$*		$1<@$2.$A>$3			resolve abbreviations
R$*<@$->$*		$1<@$2.ARPA>$3			resolve abbreviations
R$+<@$*$=w.EDU>		$2$3.EDU!$1			uucp!u@local -> local!uucp!u
