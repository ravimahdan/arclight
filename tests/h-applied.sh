# After the real "apply": real Qt plugin, terminal profile, text editor. Nothing is configured by hand here.
python3 $R/arclight.py apply >/dev/null; . $HOME/.xsessionrc; echo "Qt platform theme: $QT_QPA_PLATFORMTHEME"; sleep 1
run python3 $R/tests/gallery_qt.py; run gnome-terminal --wait -- bash -c 'ls --color=always -la /usr | head -12; for i in $(seq 0 15); do printf "\e[48;5;${i}m   \e[0m"; done; echo; sleep 40'; command -v vlc >/dev/null && run vlc --no-qt-privacy-ask
ED=$(command -v gnome-text-editor || command -v gedit || command -v mousepad); [ -n "$ED" ] && run $ED $R/src/palette.py
win 'Controls (Qt'; win Terminal; sleep 4; wmctrl -r 'Controls (Qt 6)' -e 0,20,20,600,480; wmctrl -r Terminal -e 0,20,560,900,420; wmctrl -r VLC -e 0,1000,20,860,480; wmctrl -r palette.py -e 0,1000,560,860,440; sleep 1; wmctrl -l | cut -d' ' -f5-; shot 1
