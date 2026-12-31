# Apps that load the pointer themselves (VLC, winit apps such as Platter), opened after "apply" WITHOUT a new login.
unset XCURSOR_SIZE XCURSOR_THEME; g org.cinnamon.desktop.interface cursor-size 43; mkdir -p $HOME/.icons/default; printf '[icon theme]\nInherits=Bibata-Modern-Ice\n' > $HOME/.icons/default/index.theme
find_() { wmctrl -lx | grep -i "$1" | head -1 | cut -d' ' -f1; }
up() { run "$@"; N=$(basename $1); for i in $(seq 40); do [ -n "$(find_ $N)" ] && break; sleep .2; done; sleep 2; }
at() { eval $(xdotool getwindowgeometry --shell $(find_ $N)); for x in 2 27 28 $((WIDTH/2)); do xdotool mousemove $((X+x)) $((Y+HEIGHT/2)); sleep .15; xdotool mousemove_relative 1 1; sleep .4; done; python3 -B $R/tests/pointer.py "$1" "$2" 40; }
down() { kill ${P[-1]}; sleep .5; }
if command -v platter >/dev/null; then up platter; echo "before install, for comparison: $(at 'Platter' none | sed 's,POINTER WRONG,old pointer,')"; python3 $R/arclight.py apply >/dev/null; sleep 1; echo "still open, for comparison: $(at 'Platter' none | sed 's,POINTER WRONG,old pointer,')"; down; up platter; at 'Platter, reopened' Arclight; down; else python3 $R/arclight.py apply >/dev/null; fi
if command -v vlc >/dev/null; then up vlc --no-qt-privacy-ask; at 'VLC, reopened' Arclight; down; fi
python3 $R/arclight.py accent ember >/dev/null; sleep 1; command -v platter >/dev/null && { up platter; at 'Platter, reopened in amber' Arclight-Ember; }
