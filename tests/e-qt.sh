# Real KDE Flatpak apps after the real "apply" and "accent ember". Nothing is configured by hand here.
python3 $R/arclight.py apply >/dev/null; python3 $R/arclight.py accent ember >/dev/null; . $HOME/.xsessionrc; ls $HOME/.var/app/*/data/color-schemes | grep -c colors
run flatpak run org.kde.okular; run flatpak run org.kde.dolphin; win Okular; win Dolphin; sleep 2
wmctrl -r Okular -e 0,20,30,900,560; wmctrl -r Dolphin -e 0,960,30,900,560; sleep 1; shot 1; flatpak kill org.kde.okular; flatpak kill org.kde.dolphin
