run python3 $R/tests/gallery3.py; win 'Controls (GTK'; sleep .5
xdotool mousemove 22 1060 click 1; sleep 1.5; xdotool mousemove 300 700; sleep .5; shot 1-menu; xdotool type fire; sleep 1; shot 2-search; xdotool key Escape; xdotool key Escape; sleep .6
xdotool mousemove 1884 1060 click 1; sleep 1.2; shot 3-calendar; xdotool key Escape; sleep .5
notify-send -i dialog-information 'Backup finished' 'All files are safe. Next run tonight at 21:00.'; sleep 1; js 'Main.osdWindowManager.show(-1, imports.gi.Gio.Icon.new_for_string("audio-volume-high-symbolic"), "Volume", 65, false)'; sleep .4; shot 4-notify-osd; sleep 2
run nemo $HOME; win Home; sleep 1; js 'Main.overview.show()'; sleep 1.2; shot 5-overview; js 'Main.overview.hide()'; sleep .8
xdotool keydown alt key Tab; sleep 1.2; shot 6-alttab; xdotool keyup alt; sleep .5
xdotool mousemove 1300 900 click 3; sleep .8; shot 7-context; xdotool key Escape
xdotool key alt+F2; sleep 1; shot 8-run; xdotool key Escape
