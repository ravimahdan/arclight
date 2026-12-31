# The real command, used inside a running Cinnamon: apply, switch accent, repair, undo. The desktop must follow each time and never restart.
name() { js 'Main.themeManager._theme ? imports.gi.Gio.Settings.new("org.cinnamon.theme").get_string("name") + " " + Main.getThemeStylesheet() : "none"' | cut -c1-160; }
A="python3 $R/arclight.py"; pid=$(pgrep -P $$ -x cinnamon); g org.cinnamon.theme name Mint-Y-Dark; sleep 1; echo "start:  $(name)"
run python3 $R/tests/gallery3.py; run nemo $HOME; win 'Controls (GTK'; win Home; wmctrl -r Home -e 0,960,60,900,500; wmctrl -r 'Controls (GTK 3)' -e 0,20,60,900,600
$A apply; sleep 2; echo "apply:  $(name)"; shot 1-applied; $A accent ember | tail -1; sleep 2; echo "ember:  $(name)"; shot 2-ember; $A accent arc >/dev/null; $A mode light | tail -1; sleep 2; echo "light:  $(name)"; shot 3-light; $A mode dark >/dev/null; $A repair | tail -1; $A status | grep -c CHANGED; $A undo | tail -1; sleep 1.5; echo "undo:   $(name)"; shot 3-undone
[ "$pid" = "$(pgrep -P $$ -x cinnamon)" ] && echo "cinnamon never restarted" || echo "CINNAMON RESTARTED"
