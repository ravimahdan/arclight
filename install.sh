#!/bin/bash
# Arclight installer
#   ./install.sh              everything: desktop, apps and login screen
#   ./install.sh --user       your account only, no password needed
#   ./install.sh --uninstall  remove it all and restore your previous look
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" != 0 ] || { echo "Run without sudo; it asks for your password when needed." >&2; exit 1; }
usage() { sed -n '3,5s/^# *//p' "$0" >&2; exit 2; }
[ $# -le 1 ] || usage
failed=()
finish() {
  echo
  if [ ${#failed[@]} -gt 0 ]; then echo "Not finished: ${failed[*]}. See the messages above, then run this again." >&2; exit 1; fi
  echo "$1 Log out and back in to finish."
}
case "${1:-}" in
  ''|--no-boot)      # --no-boot is from when there was a boot menu; it still works
    ./arclight.py apply
    sudo ./system.sh main || failed+=("login screen and admin apps")
    ./arclight.py icons || failed+=("icons for more apps")   # again, now that the icon package is certainly there
    finish "All installed." ;;
  --user)
    ./arclight.py apply
    finish "Installed for your account." ;;
  -u|--uninstall)
    if [ -e "$HOME/.local/share/arclight/backup.json" ]; then ./arclight.py undo || failed+=("desktop"); fi
    sudo ./system.sh undo || failed+=("login screen and admin apps")
    finish "Removed." ;;
  *) usage ;;
esac
