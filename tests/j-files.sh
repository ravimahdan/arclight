# Nemo and Dolphin with the real "apply", then Nemo again in Mint's stock theme, to tell theme effects from app design.
python3 $R/arclight.py apply >/dev/null; . $HOME/.xsessionrc
mkdir -p $HOME/Android $HOME/Applications $HOME/Videos $HOME/Public; run nemo $HOME; run flatpak run org.kde.dolphin $HOME; win Home; win Dolphin; sleep 2
wmctrl -r Dolphin -e 0,20,30,900,480; N=$(wmctrl -l | grep -v Dolphin | grep Home | cut -d' ' -f1); wmctrl -i -r $N -e 0,960,30,900,480; wmctrl -i -a $N; sleep 1; shot 1-arclight
xdotool mousemove 1010 170 click 1; sleep 1; shot 2-clicked
g org.cinnamon.desktop.interface gtk-theme Mint-Y-Dark-Aqua; g org.cinnamon.desktop.interface icon-theme Mint-Y-Aqua; sleep 2; shot 3-stock; flatpak kill org.kde.dolphin
