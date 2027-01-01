#!/usr/bin/env sh
# Reference security & patch hygiene commands (run on target FreeBSD / OpenBSD hosts)
cat <<'CMDS'
[FreeBSD - pkg / ports / base]
  pkg audit -F
  pkg updating
  freebsd-version -kru

[OpenBSD - syspatch / signify / pkg]
  doas syspatch -c
  doas signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig
  doas pkg_add -u

[pf & Wireshark/tshark]
  pfctl -nf /etc/pf.conf
  tshark -r capture.pcapng -Y "tcp.flags.reset==1 or icmp.type==3" -T fields -e frame.time -e ip.src -e ip.dst
CMDS
