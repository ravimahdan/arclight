#!/bin/bash
# Isolated Cinnamon on a virtual display: own HOME, settings, runtime dir and bus. Never touches the live session.
# usage: desk.sh THEME WxH script-to-run-inside
T=$1; SZ=$2; IN=$(realpath "$3"); R=$(cd "$(dirname "$0")/.." && pwd); W=${ARC_TMP:?}/desk-$T-$(basename "$3" .sh); D=${ARC_DISP:-:97}
rm -rf "$W"; mkdir -p "$W"/{home/.themes,home/.config/gtk-3.0,home/.config/gtk-4.0,home/.local/share/icons,home/Documents,home/Pictures,home/Music,home/Downloads,home/Desktop,shots}
RT=$(mktemp -d "${XDG_RUNTIME_DIR:-/tmp}/arc-XXXX"); trap 'fusermount3 -uq "$RT/doc" 2>/dev/null; rm -rf --one-file-system "$RT"' EXIT      # short path: sockets fail beyond 108 characters
ln -s "$R" "$W/r"                                     # a path without spaces for the scripts inside
cp -r "$R/dist/themes/$T" "$W/home/.themes/"; cp -r "$R/dist/icons/$T" "$W/home/.local/share/icons/"
for v in 3.0 4.0; do printf '[Settings]\ngtk-theme-name=%s\ngtk-icon-theme-name=%s\ngtk-font-name=Ubuntu 12\ngtk-cursor-theme-name=%s\n' $T $T $T > "$W/home/.config/gtk-$v/settings.ini"; done
Xvfb $D -screen 0 ${SZ}x24 +extension GLX +extension RANDR -nolisten tcp >"$W/xvfb.log" 2>&1 & X=$!
sleep 1
env -i PATH=/usr/bin:/bin HOME="$W/home" USER=tester LANG=en_US.UTF-8 DISPLAY=$D XDG_RUNTIME_DIR="$RT" XDG_CURRENT_DESKTOP=X-Cinnamon XDG_SESSION_TYPE=x11 XDG_DATA_DIRS=/usr/local/share:/usr/share \
  LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 GTK3_MODULES=xapp-gtk3-module NO_AT_BRIDGE=1 T=$T R="$W/r" W="$W" IN="$IN" PRE="$ARC_PRE" RH="$HOME" timeout 55 dbus-run-session -- bash -c '
  g() { gsettings set "$@"; }
  I=org.cinnamon.desktop.interface; g $I gtk-theme $T; g $I icon-theme $T; g $I cursor-theme $T; g $I font-name "Ubuntu 12"
  g org.gnome.desktop.interface gtk-theme $T; g org.gnome.desktop.interface icon-theme $T; g org.gnome.desktop.interface color-scheme prefer-dark; g org.x.apps.portal color-scheme prefer-dark
  g org.cinnamon.theme name $T; g org.cinnamon.desktop.wm.preferences theme $T; g org.cinnamon.desktop.wm.preferences titlebar-font "Ubuntu Medium 12"
  g org.cinnamon.desktop.background picture-uri "file://$R/dist/backgrounds/$T.jpg"; g org.cinnamon.desktop.background picture-options zoom
  [ -n "$PRE" ] && . "$PRE"
  cinnamon --replace >"$W/cinnamon.log" 2>&1 & C=$!
  python3 "$R/tests/setbg.py" 2>>$W/apps.log; B=; csd-xsettings >/dev/null 2>&1 & XS=$!
  for i in $(seq 60); do gdbus call --session --dest org.Cinnamon --object-path /org/Cinnamon --method org.Cinnamon.Eval "Main.layoutManager._startingUp === false || Main.panelManager.panels.length>0" 2>/dev/null | grep -q "true, .true" && break; sleep .3; done; sleep 2
  win() { for i in $(seq 40); do wmctrl -l | grep -qF "$1" && return; sleep .2; done; echo "window never appeared: $1"; }
  P=(); run() { "$@" >>$W/apps.log 2>&1 & P+=($!); }; stopall() { kill "${P[@]}" 2>/dev/null; P=(); sleep .5; }
  shot() { python3 "$R/tests/shot.py" "$W/shots/$1.png"; }
  js() { gdbus call --session --dest org.Cinnamon --object-path /org/Cinnamon --method org.Cinnamon.Eval "$1"; }
  . "$IN"
  stopall; pgrep -P $$ -x cinnamon >/dev/null && echo "cinnamon alive at end: yes" || echo "cinnamon alive at end: NO"; kill $C $B $XS 2>/dev/null; sleep .3' 2>"$W/session.log"
kill $X 2>/dev/null; echo "log: $W/cinnamon.log"
