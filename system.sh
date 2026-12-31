#!/bin/bash
# Admin-level half of Arclight. Run with sudo.
#   sudo ./system.sh main           login screen, admin apps, and the packages the theme needs (icons, Qt)
#   sudo ./system.sh remove-boot    take out the boot menu and splash of earlier versions
#   sudo ./system.sh undo           remove all of it and restore the login screen
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
umask 022
STATE=/var/lib/arclight
CONF=/etc/lightdm/slick-greeter.conf
GRUB_CFG=/etc/default/grub.d/99_arclight.cfg
GRUB_PICTURE=/etc/grub.d/06_arclight
GRUB_DIR=/boot/grub/themes/arclight
SPLASH=/usr/share/plymouth/themes/arclight
LOOKS=(Arclight{,-Ember,-Fern,-Iris,-Rose,-Cobalt}{,-Light})
PACKAGES="papirus-icon-theme qt5ct qt6ct"

die() { echo "$*" >&2; exit 1; }

need() { # stop before touching anything if the theme files are incomplete
  local f
  for f in "$@"; do [ -e "dist/$f" ] || die "Theme files are missing (dist/$f), so nothing was changed. Run: python3 src/build_all.py"; done
}

put() { # copy next to the target, then swap, so a full disk never leaves half a theme
  rm -rf "$2.new"
  cp -r --no-preserve=ownership "$1" "$2.new" || { rm -rf "$2.new"; die "Could not copy $1. The old files are untouched."; }
  chmod -R a+rX,go-w "$2.new"
  rm -rf "$2"
  mv "$2.new" "$2"
}

greeter() { # "set" our five login-screen settings, or "restore" them and keep anything else changed since
  python3 -I - "$1" "$CONF" "$STATE/slick-greeter.conf" <<'P'
import configparser, os, subprocess, sys
mode, conf, saved = sys.argv[1:]
OURS = {'background': '/usr/share/backgrounds/arclight/Arclight.jpg', 'theme-name': 'Arclight', 'icon-theme-name': 'Arclight',
        'cursor-theme-name': 'Arclight', 'draw-grid': 'false'}

def load(path):
    c = configparser.RawConfigParser(strict=False, comment_prefixes=('#', ';'))
    c.optionxform = str
    text = open(path, encoding='utf-8', errors='surrogateescape').read() if os.path.exists(path) else ''
    try:
        c.read_string(text)
    except configparser.Error:
        c = load(os.devnull)                      # LightDM can't read such a file either; the original stays in the backup
        c.remove_section('Greeter')
    if not c.has_section('Greeter'):
        c.add_section('Greeter')
    return c

now = load(conf)
if mode == 'restore':
    old = load(saved)
    want = {s: dict(old.items(s)) for s in old.sections()}
    want['Greeter'].update(OURS)
    if {s: dict(now.items(s)) for s in now.sections()} == want:      # untouched since: exact original
        if os.path.exists(saved):
            subprocess.run(['cp', '-a', saved, conf], check=True)
        elif os.path.exists(conf):
            os.remove(conf)
        sys.exit()
    for k, v in OURS.items():
        if now.get('Greeter', k, fallback=None) == v:
            if old.has_option('Greeter', k):
                now.set('Greeter', k, old.get('Greeter', k))
            else:
                now.remove_option('Greeter', k)
else:
    for k, v in OURS.items():
        now.set('Greeter', k, v)
with open(conf + '.new', 'w', encoding='utf-8', errors='surrogateescape') as f:
    now.write(f, space_around_delimiters=False)
os.chmod(conf + '.new', 0o644)
os.replace(conf + '.new', conf)
P
}

main() {
  local n p missing=()
  need backgrounds/Arclight.jpg
  for n in "${LOOKS[@]}"; do need "themes/$n" "icons/$n/cursors/left_ptr" "icons/$n-Apps/index.theme"; done
  mkdir -p "$STATE" /usr/share/backgrounds
  for n in "${LOOKS[@]}"; do
    put "dist/themes/$n" "/usr/share/themes/$n"
    for i in "$n" "$n-Apps"; do
      put "dist/icons/$i" "/usr/share/icons/$i"
      gtk-update-icon-cache -qf "/usr/share/icons/$i" || echo "Note: no icon cache for $i; icons still work."
    done
  done
  put dist/backgrounds /usr/share/backgrounds/arclight
  if [ ! -e "$STATE/greeter.saved" ]; then
    if [ -f "$CONF" ]; then cp -a "$CONF" "$STATE/slick-greeter.conf"; fi
    touch "$STATE/greeter.saved"
  fi
  greeter set
  echo "Login screen and admin apps: done."
  for p in $PACKAGES; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q 'ok installed' || missing+=("$p")
  done
  if [ ${#missing[@]} -gt 0 ]; then
    printf '%s\n' "${missing[@]}" >> "$STATE/qt.added"
    apt-get install -y "${missing[@]}" || die "NOT INSTALLED: ${missing[*]}. Icons or Qt apps may look different until you run this again while online."
  fi
  echo "Icons and Qt apps: done. Log out and back in to see them change."
  if [ -e "$GRUB_CFG" ] || [ -d "$SPLASH" ]; then echo "Arclight no longer has a boot menu. To get your earlier one back: sudo ./system.sh remove-boot"; fi
}

remove_boot() { # Arclight used to have its own boot menu and splash; this puts back the ones you had before
  if [ -e "$GRUB_CFG" ] || [ -e "$GRUB_PICTURE" ] || [ -e "$GRUB_DIR" ]; then
    rm -f "$GRUB_CFG" "$GRUB_PICTURE"
    update-grub
    rm -rf "$GRUB_DIR"
    echo "Boot menu: your earlier one is back."
  fi
  if [ -d "$SPLASH" ]; then
    update-alternatives --remove default.plymouth "$SPLASH/arclight.plymouth"
    update-initramfs -u
    rm -rf "$SPLASH"                 # last, so that running this again finishes the job if something above failed
    echo "Splash: your earlier one is back."
  fi
}

undo() {
  local n
  if [ -e "$STATE/greeter.saved" ]; then greeter restore; fi
  remove_boot
  for n in "${LOOKS[@]}"; do rm -rf "/usr/share/themes/$n" "/usr/share/icons/$n" "/usr/share/icons/$n-Apps"; done
  rm -rf /usr/share/backgrounds/arclight
  if [ -s "$STATE/qt.added" ]; then echo "Left installed (harmless): $(sort -u "$STATE/qt.added" | tr '\n' ' ')"; fi
  rm -rf "$STATE"
  echo "System parts removed."
}

if [ $# != 1 ] || [[ ! "$1" =~ ^(main|remove-boot|undo)$ ]]; then sed -n '2,5p' "$0" >&2; exit 2; fi
[ "$(id -u)" = 0 ] || die "Run with sudo."
"${1//-/_}"
