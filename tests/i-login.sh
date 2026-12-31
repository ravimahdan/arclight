# The real login screen program in its own test mode, reading /etc/lightdm/slick-greeter.conf as installed.
# Its sample user's wallpaper is swapped for a file nobody can read, like yours is for the login screen (your home folder is private).
U=$(grep -oP 'Making background \K\S+(?= at)' <(timeout 4 /usr/sbin/slick-greeter --test-mode 2>&1) | grep '^/' | grep -v arclight | head -1); echo "sample wallpaper: $U"
touch $W/locked; chmod 000 $W/locked
run bwrap --dev-bind / / --ro-bind $W/locked "$U" /usr/sbin/slick-greeter --test-mode; sleep 6; shot 1; xdotool type abc; sleep .7; shot 2; grep -iE "can.t read|falling back|Error loading" $W/apps.log | sort -u | head -3
