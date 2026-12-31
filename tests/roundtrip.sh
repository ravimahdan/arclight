#!/bin/bash
# Fake account with your real starting state -> apply -> accent -> undo -> must be identical.
R=$(cd "$(dirname "$0")/.." && pwd); W=$ARC_TMP/rtrip; rm -rf $W; mkdir -p $W/{h/.config/{gtk-4.0,gtk-3.0,Code/User},h/.icons,h/.local/share/icons,rt}; chmod 700 $W/rt; RH=$HOME
cp -a $RH/.config/gtk-4.0/. $W/h/.config/gtk-4.0/; cp -a $RH/.icons/default $W/h/.icons/; cp -a $RH/.local/share/icons/default $W/h/.local/share/icons/
printf '// my settings\n{\n    "editor.fontSize": 14,\n    "workbench.colorTheme": "GitHub Dark Default",\n    "files.autoSave": "off"\n}\n' > $W/h/.config/Code/User/settings.json
dconf dump / > $W/live.dconf
env -i PATH=/usr/bin:/bin HOME=$W/h USER=t XDG_RUNTIME_DIR=$W/rt DISPLAY= DONT_PROMPT_WSL_INSTALL=1 W=$W R=$R timeout 55 dbus-run-session -- bash -c '
 dconf load / < $W/live.dconf
 snap() { (cd $HOME; dconf dump /; find .var -name "*.colors"; find .config/gtk-4.0 .config/Code/User .icons .local/share/icons .themes .xsessionrc .config/kdeglobals .config/qt5ct .config/qt6ct .local/share/color-schemes .local/bin .local/share/arclight \( -type l -printf "%p -> %l\n" -o -type f -exec md5sum {} \; \) 2>/dev/null | sort); }
 snap > $W/before; $R/arclight.py apply; $HOME/.local/bin/arclight status; $HOME/.local/bin/arclight accent ember; $HOME/.local/bin/arclight apply | tail -1; $HOME/.local/bin/arclight status | head -2
 grep -n colorTheme $HOME/.config/Code/User/settings.json; $HOME/.local/bin/arclight undo; snap > $W/after' 2>&1 | grep -v 'dbus-daemon'
diff $W/before $W/after && echo "ROUND TRIP: identical ($(wc -l < $W/before) settings and files compared)"
