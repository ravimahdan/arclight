# System Settings > Themes, the real one. Arclight must show its own preview.
run cinnamon-settings themes; for i in $(seq 40); do wmctrl -l | grep -qi 'themes' && break; sleep .25; done; sleep 3; shot 1
W1=$(wmctrl -l | grep -i themes | head -1 | cut -d' ' -f1); echo "window: $(wmctrl -l | grep -i themes)"; xdotool search --name '^Themes$' >/dev/null; wmctrl -i -r $W1 -e 0,100,40,1000,960; sleep 1; shot 2
