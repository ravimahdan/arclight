#!/usr/bin/env python3
"""arclight - apply, tune or fully undo the Arclight desktop theme. Works on your user account only; never needs sudo."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

H = Path.home(); SELF = Path(__file__).resolve().parent
SHARE = H / '.local/share/arclight'                       # installed copy, so the download folder can be deleted
SRC = SELF / 'dist' if (SELF / 'dist').is_dir() else SELF
BACKUP = SHARE / 'backup.json'; KEEP = SHARE / 'backup-files'; CFG = H / '.config'
NAMES = {'arc': 'Arclight', 'ember': 'Arclight-Ember'}; ACCENT_RGB = {'arc': '#5cc4d8', 'ember': '#e0ab66'}
PROFILE = 'a7c11947-5c4d-4a8e-9f00-a7c119470001'; TERM = '/org/gnome/terminal/legacy/profiles:/'
IFACE, GIFACE, NIGHT = '/org/cinnamon/desktop/interface/', '/org/gnome/desktop/interface/', '/org/cinnamon/settings-daemon/plugins/color/'
KEYS = [IFACE + k for k in ('gtk-theme', 'icon-theme', 'cursor-theme')] + [GIFACE + k for k in ('gtk-theme', 'icon-theme', 'cursor-theme', 'color-scheme')] + \
    ['/org/x/apps/portal/color-scheme', '/org/x/apps/portal/accent-rgb', '/org/cinnamon/theme/name', '/org/cinnamon/desktop/wm/preferences/theme',
     '/org/cinnamon/desktop/background/picture-uri', '/org/cinnamon/desktop/background/picture-options',
     NIGHT + 'night-light-enabled', NIGHT + 'night-light-temperature', NIGHT + 'night-light-schedule-mode', TERM + 'default', TERM + 'list']
FILES = [CFG / 'gtk-4.0/gtk.css', CFG / 'gtk-4.0/gtk-dark.css', CFG / 'gtk-4.0/assets', CFG / 'kdeglobals', CFG / 'qt5ct/qt5ct.conf', CFG / 'qt6ct/qt6ct.conf',
         H / '.icons/default/index.theme', H / '.local/share/icons/default/index.theme']
EDITORS = {'code': CFG / 'Code/User/settings.json', 'codium': CFG / 'VSCodium/User/settings.json'}
XS, MARK = H / '.xsessionrc', ('# >>> arclight', '# <<< arclight')

def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
def dread(k): return sh('dconf', 'read', k).stdout.strip() or None
def dset(k, v): sh('dconf', 'write', k, v) if v is not None else sh('dconf', 'reset', k)
def q(v): return "'" + v + "'"
def say(ok, what): print(('  ok    ' if ok else '  skip  ') + what)
def write(p, t):
    if p.is_symlink(): p.unlink()                         # never write through a link into another theme
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)
def tree(a, b):
    tmp = b.with_name(b.name + '.arclight-new'); shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(a, tmp)
    if b.exists(): shutil.rmtree(b)
    tmp.rename(b)

def backup():
    """Recorded once, before the first change. Re-applying never overwrites your original state."""
    if BACKUP.exists(): return
    KEEP.mkdir(parents=True, exist_ok=True); st = dict(time=time.strftime('%Y-%m-%d %H:%M'), keys={k: dread(k) for k in KEYS}, files={}, editors={})
    for i, f in enumerate(FILES):
        if f.is_symlink(): st['files'][str(f)] = ['link', os.readlink(f)]
        elif f.is_file(): shutil.copy2(f, KEEP / str(i)); st['files'][str(f)] = ['file', str(i)]
        elif f.is_dir(): shutil.copytree(f, KEEP / str(i), dirs_exist_ok=True); st['files'][str(f)] = ['dir', str(i)]
        else: st['files'][str(f)] = ['none', '']
    for n, p in EDITORS.items():
        m = re.search(r'"workbench\.colorTheme"\s*:\s*"([^"]*)"', p.read_text()) if p.is_file() else None
        st['editors'][n] = m.group(1) if m else None
    tmp = BACKUP.with_suffix('.tmp'); tmp.write_text(json.dumps(st, indent=1)); tmp.rename(BACKUP)
    print(f'  saved your current look to {BACKUP}')

def editor_theme(p, value):
    if not p.is_file(): return False
    t = p.read_text(); pat = r'("workbench\.colorTheme"\s*:\s*)"[^"]*"'
    if value is None: n = re.sub(r'\s*"workbench\.colorTheme"\s*:\s*"[^"]*",?', '', t, count=1)
    elif re.search(pat, t): n = re.sub(pat, lambda m: m.group(1) + json.dumps(value), t, count=1)
    else: n = re.sub(r'\{', '{\n    "workbench.colorTheme": ' + json.dumps(value) + (',' if '"' in t else ''), t, count=1)
    if n != t: p.write_text(n)
    return True

def qfont(key):
    """Your own desktop font in the form Qt expects, so Qt apps use the same one as everything else."""
    v = sh('gsettings', 'get', 'org.gnome.desktop.interface', key).stdout.strip().strip("'"); m = re.match(r'(.+?) (\d+(?:\.\d+)?)$', v)
    fam, size = m.groups() if m else ('Ubuntu', '12')
    return f'{fam},{size},-1,5,50,0,0,0,0,0'

def scheme_dirs():
    """KDE apps look a scheme up by name; sandboxed ones can only see their own data folder."""
    v = H / '.var/app'; ids = sh('flatpak', 'list', '--app', '--columns=application').stdout.split() if shutil.which('flatpak') else []
    return [H / '.local/share/color-schemes'] + [v / i / 'data/color-schemes' for i in ids if i.startswith('org.kde.')]

def terminal(accent):
    out = sh('gsettings', 'get', 'org.gnome.Terminal.ProfilesList', 'list')
    if out.returncode: return say(False, 'GNOME Terminal not installed')
    ids = re.findall(r'[0-9a-f-]{36}', out.stdout); cur = re.findall(r'[0-9a-f-]{36}', sh('gsettings', 'get', 'org.gnome.Terminal.ProfilesList', 'default').stdout)
    if cur and cur[0] != PROFILE: # keep your font, size and spacing; change colours only
        sh('dconf', 'load', f'{TERM}:{PROFILE}/', input=sh('dconf', 'dump', f'{TERM}:{cur[0]}/').stdout)
    t = json.loads((SHARE / 'config/terminal.json').read_text())[NAMES[accent]]; p = f'{TERM}:{PROFILE}/'
    for k, v in {'visible-name': q('Arclight'), 'use-theme-colors': 'false', 'background-color': q(t['background']), 'foreground-color': q(t['foreground']), 'cursor-colors-set': 'true',
                 'cursor-background-color': q(t['cursor']), 'cursor-foreground-color': q(t['background']), 'bold-is-bright': 'false', 'palette': '[' + ', '.join(q(c) for c in t['palette']) + ']'}.items(): dset(p + k, v)
    dset(TERM + 'list', '[' + ', '.join(q(i) for i in dict.fromkeys(ids + [PROFILE])) + ']'); dset(TERM + 'default', q(PROFILE)); say(True, 'terminal (new "Arclight" profile, your old one is kept)')

def install():
    SHARE.mkdir(parents=True, exist_ok=True)
    if SRC.resolve() != SHARE.resolve():
        for d in ('config', 'backgrounds', 'themes', 'icons'): tree(SRC / d, SHARE / d)
        shutil.copy2(Path(__file__).resolve(), SHARE / 'arclight.py')
    b = H / '.local/bin/arclight'; b.parent.mkdir(parents=True, exist_ok=True); b.unlink(missing_ok=True); b.symlink_to(SHARE / 'arclight.py'); os.chmod(SHARE / 'arclight.py', 0o755)
    for n in NAMES.values():
        (H / '.themes').mkdir(exist_ok=True); tree(SHARE / 'themes' / n, H / '.themes' / n); tree(SHARE / 'icons' / n, H / '.local/share/icons' / n)
        sh('gtk-update-icon-cache', '-qf', str(H / '.local/share/icons' / n))

def apply(accent, first=True):
    n = NAMES[accent]
    if first: backup(); install()
    write(CFG / 'gtk-4.0/gtk.css', (SHARE / f'config/gtk-4.0/{n}.css').read_text())
    for x in ('gtk-dark.css', 'assets'):                  # links left behind by earlier themes; saved in the backup
        p = CFG / 'gtk-4.0' / x
        if p.is_symlink(): p.unlink()
    write(CFG / 'kdeglobals', (SHARE / f'config/kde/{n}.colors').read_text())
    for d in scheme_dirs():
        for x in NAMES.values(): write(d / f'{x}.colors', (SHARE / f'config/kde/{x}.colors').read_text())
    for v in '56':
        write(CFG / f'qt{v}ct/qt{v}ct.conf', f'[Appearance]\ncolor_scheme_path={SHARE}/config/qtct/{n}.conf\ncustom_palette=true\nicon_theme={n}\nstandard_dialogs=gtk3\nstyle=Fusion\n\n[Fonts]\nfixed="{qfont('monospace-font-name')}"\ngeneral="{qfont('font-name')}"\n')
    t = XS.read_text() if XS.exists() else ''
    if MARK[0] not in t:
        with XS.open('a') as f: f.write(f'{MARK[0]}\n# Qt apps follow the theme, but only once qt5ct and qt6ct are installed.\nif command -v qt5ct >/dev/null && command -v qt6ct >/dev/null; then export QT_QPA_PLATFORMTHEME=qt5ct; fi\n{MARK[1]}\n')
    say(True, 'GTK 4, Flatpak, KDE and Qt colours')
    cursor = 'Bibata-Modern-Ice' if Path('/usr/share/icons/Bibata-Modern-Ice').is_dir() else None
    for i in (IFACE, GIFACE):
        dset(i + 'gtk-theme', q(n)); dset(i + 'icon-theme', q(n))
        if cursor: dset(i + 'cursor-theme', q(cursor))
    if cursor:
        for d in (H / '.icons/default', H / '.local/share/icons/default'): write(d / 'index.theme', f'[icon theme]\nInherits={cursor}\n')
    dset(GIFACE + 'color-scheme', q('prefer-dark')); dset('/org/x/apps/portal/color-scheme', q('prefer-dark')); dset('/org/x/apps/portal/accent-rgb', q(ACCENT_RGB[accent]))
    dset('/org/cinnamon/desktop/wm/preferences/theme', q(n)); dset('/org/cinnamon/theme/name', q(n)); say(True, 'windows, apps, icons, pointer and Cinnamon')
    dset('/org/cinnamon/desktop/background/picture-options', q('zoom')); dset('/org/cinnamon/desktop/background/picture-uri', q(f'file://{SHARE}/backgrounds/{n}.jpg')); say(True, 'wallpaper on every monitor')
    terminal(accent)
    for cmd, p in EDITORS.items():
        if shutil.which(cmd) and p.parent.is_dir():
            r = sh(cmd, '--install-extension', str(SHARE / 'config/vscode/arclight.vsix'), '--force') if first else None
            if r and r.returncode: say(False, f'{cmd}: {r.stderr.strip()[:90]}'); continue
            if not p.exists(): p.write_text('{\n}\n')
            say(editor_theme(p, 'Arclight' if accent == 'arc' else 'Arclight Ember'), f'{cmd} editor theme')
    (SHARE / 'accent').write_text(accent)

def comfort(on):
    if on: dset(NIGHT + 'night-light-schedule-mode', q('auto')); dset(NIGHT + 'night-light-temperature', 'uint32 5000')
    dset(NIGHT + 'night-light-enabled', 'true' if on else 'false'); say(True, 'evening warmth ' + ('on: 5000 K from sunset to sunrise' if on else 'off'))

UNIT = CFG / 'systemd/user'
def breaks(on):
    if on:
        cmd = f"/usr/bin/python3 {SHARE}/arclight.py _break"
        write(UNIT / 'arclight-break.service', f'[Unit]\nDescription=Arclight eye break\n[Service]\nType=oneshot\nExecStart={cmd}\n')
        write(UNIT / 'arclight-break.timer', '[Unit]\nDescription=Arclight eye break every 20 minutes\n[Timer]\nOnActiveSec=20min\nOnUnitActiveSec=20min\n[Install]\nWantedBy=timers.target\n')
        sh('systemctl', '--user', 'daemon-reload'); sh('systemctl', '--user', 'enable', '--now', 'arclight-break.timer')
    else:
        sh('systemctl', '--user', 'disable', '--now', 'arclight-break.timer')
        for x in ('service', 'timer'): (UNIT / f'arclight-break.{x}').unlink(missing_ok=True)
        sh('systemctl', '--user', 'daemon-reload')
    say(True, 'eye-break reminder ' + ('every 20 minutes, silent in full screen' if on else 'off'))
def _break():
    w = re.search(r'0x[0-9a-f]+', sh('xprop', '-root', '_NET_ACTIVE_WINDOW').stdout)
    if w and 'FULLSCREEN' in sh('xprop', '-id', w.group(0), '_NET_WM_STATE').stdout: return
    if 'is active' in sh('cinnamon-screensaver-command', '-q').stdout.replace('inactive', ''): return
    sh('notify-send', '-u', 'low', '-t', '15000', '-i', 'weather-clear-symbolic', 'Rest your eyes', 'Look at something far away for 20 seconds.')

def undo():
    if not BACKUP.exists(): sys.exit('Nothing to undo: Arclight has not been applied.')
    st = json.loads(BACKUP.read_text()); breaks(False)
    for k, v in st['keys'].items(): dset(k, v)
    sh('dconf', 'reset', '-f', f'{TERM}:{PROFILE}/')
    for f, (kind, v) in st['files'].items():
        p = Path(f)
        if p.is_symlink() or p.is_file(): p.unlink()
        elif p.is_dir() and kind == 'dir': shutil.rmtree(p)
        p.parent.mkdir(parents=True, exist_ok=True)
        if kind == 'link': p.symlink_to(v)
        elif kind == 'file': shutil.copy2(KEEP / v, p)
        elif kind == 'dir': shutil.copytree(KEEP / v, p)
    for d in scheme_dirs():
        for x in NAMES.values(): (d / f'{x}.colors').unlink(missing_ok=True)
        try: d.rmdir()
        except OSError: pass
    for v in '56':
        try: (CFG / f'qt{v}ct').rmdir()
        except OSError: pass
    if XS.exists():
        t = re.sub(re.escape(MARK[0]) + r'.*?' + re.escape(MARK[1]) + r'\n?', '', XS.read_text(), flags=re.S)
        XS.write_text(t) if t.strip() else XS.unlink()
    for cmd, v in st['editors'].items():
        if shutil.which(cmd) and EDITORS[cmd].exists(): editor_theme(EDITORS[cmd], v); v is None and re.fullmatch(r'\{\s*\}\s*', EDITORS[cmd].read_text()) and EDITORS[cmd].unlink(); sh(cmd, '--uninstall-extension', 'local.arclight')
    for n in NAMES.values(): shutil.rmtree(H / '.themes' / n, ignore_errors=True); shutil.rmtree(H / '.local/share/icons' / n, ignore_errors=True)
    (H / '.local/bin/arclight').unlink(missing_ok=True); shutil.rmtree(SHARE); print('  Your previous look is back.')

def status():
    if not BACKUP.exists(): return print('Arclight is not applied.')
    n = NAMES[(SHARE / 'accent').read_text().strip()]; bad = 0
    print(f"Arclight, {n}. Original look saved {json.loads(BACKUP.read_text())['time']}.")
    chk = [(k.strip('/').replace('/', '.'), (dread(k) or '').strip("'") == n) for k in (IFACE + 'gtk-theme', IFACE + 'icon-theme', '/org/cinnamon/theme/name', '/org/cinnamon/desktop/wm/preferences/theme')]
    chk += [('gtk-4.0 colours', not (CFG / 'gtk-4.0/gtk.css').is_symlink() and 'Arclight' in (CFG / 'gtk-4.0/gtk.css').read_text()), ('kde colours', f'Name={n}\n' in (CFG / 'kdeglobals').read_text())]
    for w, ok in chk: bad += not ok; print(('  ok       ' if ok else '  CHANGED  ') + w)
    for w, f in (('Qt app plugin', '/usr/bin/qt6ct'), ('admin apps and login', '/usr/share/themes/Arclight')): print(('  ok       ' if Path(f).exists() else '  not yet  ') + w + ('' if Path(f).exists() else '  (needs system.sh)'))
    if bad: print("Something else changed the theme. Run 'arclight repair'.")

USE = """arclight apply            install and switch everything (saves your current look first)
arclight accent arc|ember cool cyan, or warm amber for late hours
arclight comfort on|off   slightly warmer screen at night (off unless you turn it on)
arclight breaks on|off    20-second eye break every 20 minutes
arclight status           check that every part still matches
arclight repair           put every part back in step
arclight undo             restore exactly what you had before"""
def main(a):
    if os.geteuid() == 0: sys.exit('Run this as yourself, not with sudo.')
    c = a[0] if a else ''; cur = (SHARE / 'accent').read_text().strip() if (SHARE / 'accent').exists() else 'arc'
    if c == 'apply': apply(cur); print("Done. 'arclight undo' puts everything back.")
    elif c == 'accent' and a[1:] and a[1] in NAMES and BACKUP.exists(): apply(a[1], first=False)
    elif c == 'repair' and BACKUP.exists(): apply(cur)
    elif c == 'comfort' and a[1:] in (['on'], ['off']) and BACKUP.exists(): comfort(a[1] == 'on')
    elif c == 'breaks' and a[1:] in (['on'], ['off']) and BACKUP.exists(): breaks(a[1] == 'on')
    elif c == 'undo': undo()
    elif c == 'status': status()
    elif c == '_break': _break()
    else: print(USE)
main(sys.argv[1:])
