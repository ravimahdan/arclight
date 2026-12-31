run python3 $R/tests/gallery_adw.py; run python3 $R/tests/gallery_qt.py; run python3 $R/tests/gallery3.py --csd
win 'Settings (lib'; win 'Controls (Qt'; win 'Controls (GTK'; sleep 1
wmctrl -r 'Settings (libadwaita)' -e 0,20,20,740,680; wmctrl -r 'Controls (Qt 6)' -e 0,800,40,560,460; wmctrl -r 'Controls (GTK 3)' -e 0,1000,420,900,600; sleep 1; shot 1
