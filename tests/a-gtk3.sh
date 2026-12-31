run python3 $R/tests/gallery3.py; run nemo $HOME; run gnome-terminal --wait -- bash -c 'ls --color=always -la /usr | head -14; for i in $(seq 0 15); do printf "\e[48;5;${i}m   \e[0m"; done; echo; sleep 40'; command -v xed >/dev/null && run xed $R/src/palette.py
win 'Controls (GTK 3)'; win Home; command -v xed >/dev/null && win palette.py; sleep 2
wmctrl -r 'Controls (GTK 3)' -e 0,20,20,900,600; wmctrl -r Home -e 0,960,20,900,480; wmctrl -r Terminal -e 0,20,680,860,300; wmctrl -r palette.py -e 0,960,560,900,420; wmctrl -a Home; sleep 1; shot 1
