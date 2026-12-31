# After the real "apply": which pointer does the X server really show over each kind of app? Size 43, like the owner's desktop.
python3 $R/arclight.py apply >/dev/null; g org.cinnamon.desktop.interface cursor-size 43; sleep .5; . $HOME/.xsessionrc; sleep 1
run python3 $R/tests/gallery3.py; run python3 $R/tests/gallery_adw.py; run python3 $R/tests/gallery_qt.py; run flatpak run org.kde.dolphin $HOME; run flatpak run org.kde.okular
win 'Controls (GTK 3)'; win 'Controls (Qt'; win 'Settings (lib'; win Dolphin; win Okular; sleep 1
wmctrl -r 'Controls (GTK 3)' -e 0,20,20,600,460; wmctrl -r 'Controls (Qt 6)' -e 0,660,20,560,460; wmctrl -r 'Settings (libadwaita)' -e 0,1260,20,600,460; wmctrl -r Dolphin -e 0,20,540,800,440; wmctrl -r Okular -e 0,900,540,800,440; sleep 1
at() { xdotool mousemove $1 $2; sleep .2; xdotool mousemove_relative 3 3; sleep .7; python3 $R/tests/pointer.py "$3" "$4" 40; }
at 1880 1000 desktop Arclight; at 300 400 'GTK 3' Arclight; at 900 400 'Qt 6' Arclight; at 1500 400 libadwaita Arclight; at 500 850 'Dolphin (Flatpak)' Arclight; at 1400 900 'Okular (Flatpak)' Arclight; at 960 1068 panel Arclight
python3 $R/arclight.py accent ember >/dev/null; sleep 2; at 1880 1000 'desktop, amber' Arclight-Ember; at 300 400 'GTK 3, amber' Arclight-Ember; at 960 1068 'panel, amber' Arclight-Ember
flatpak kill org.kde.dolphin; flatpak kill org.kde.okular
