#!/usr/bin/env python3
"""arclight - apply, tune or fully undo the Arclight desktop theme. Works on your user account only; never needs sudo."""
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    import appicons
except ImportError:
    appicons = None                                       # undo has to work even then

HOME = Path.home()
SELF = Path(__file__).resolve().parent
SHARE = HOME / '.local/share/arclight'                    # installed copy, so the download folder can be deleted
SRC = SELF / 'dist' if (SELF / 'dist').is_dir() else SELF
BACKUP, KEEP = SHARE / 'backup.json', SHARE / 'backup-files'
CFG = HOME / '.config'
UNIT = CFG / 'systemd/user'
COMMAND = HOME / '.local/bin/arclight'
XSESSION = HOME / '.xsessionrc'
THEMES, ICONS = HOME / '.themes', HOME / '.local/share/icons'
AUTOSTART = CFG / 'autostart/arclight-icons.desktop'
POINTERS = HOME / '.icons'                                # the only folder of yours that the X pointer library searches

ACCENTS = {'arc': ('#5cc4d8', '#0f6b80'), 'ember': ('#e0ab66', '#885716'), 'fern': ('#69c287', '#256f3e'),      # in the dark look, in the light look
           'iris': ('#bb9cf1', '#734aba'), 'rose': ('#ea90b4', '#aa3664'), 'cobalt': ('#84acf1', '#2b5fb7')}
LIGHT = '-light'                                          # a look is an accent, with this added when it is light: 'fern', 'fern-light'
NAMES = {a + x: 'Arclight' + ('' if a == 'arc' else '-' + a.title()) + x.title() for a in ACCENTS for x in ('', LIGHT)}
EDITOR_NAMES = {look: name.replace('-', ' ') for look, name in NAMES.items()}
ACCENT_RGB = {a + x: rgb[bool(x)] for a, rgb in ACCENTS.items() for x in ('', LIGHT)}
PARTS = ('config', 'backgrounds', 'themes', 'icons', 'app-icons')

PROFILE = 'a7c11947-5c4d-4a8e-9f00-a7c119470001'
TERM = '/org/gnome/terminal/legacy/profiles:/'
TERM_FRAME = '/org/gnome/terminal/legacy/theme-variant'
IFACE, GIFACE = '/org/cinnamon/desktop/interface/', '/org/gnome/desktop/interface/'
NIGHT = '/org/cinnamon/settings-daemon/plugins/color/'
SHELL_THEME, WM_THEME = '/org/cinnamon/theme/name', '/org/cinnamon/desktop/wm/preferences/theme'
WALL = '/org/cinnamon/desktop/background/'
PORTAL = '/org/x/apps/portal/'
KEYS = [i + k for i in (IFACE, GIFACE) for k in ('gtk-theme', 'icon-theme', 'cursor-theme')] + [
    GIFACE + 'color-scheme', PORTAL + 'color-scheme', PORTAL + 'accent-rgb', SHELL_THEME, WM_THEME,
    WALL + 'picture-uri', WALL + 'picture-options',
    NIGHT + 'night-light-enabled', NIGHT + 'night-light-temperature', NIGHT + 'night-light-schedule-mode',
    TERM + 'default', TERM + 'list', TERM_FRAME]
CURSOR_FILES = [HOME / '.icons/default/index.theme', ICONS / 'default/index.theme']
FILES = [CFG / 'gtk-4.0/gtk.css', CFG / 'gtk-4.0/gtk-dark.css', CFG / 'gtk-4.0/assets', CFG / 'kdeglobals',
         CFG / 'qt5ct/qt5ct.conf', CFG / 'qt6ct/qt6ct.conf', *CURSOR_FILES]
EDITORS = {'code': CFG / 'Code/User/settings.json', 'codium': CFG / 'VSCodium/User/settings.json'}

MARK = ('# >>> arclight', '# <<< arclight')
XBLOCK = f"""{MARK[0]}
# Qt apps follow the theme, but only once qt5ct and qt6ct are installed.
if command -v qt5ct >/dev/null && command -v qt6ct >/dev/null; then export QT_QPA_PLATFORMTHEME=qt5ct; fi
# Qt and Flatpak apps don't ask the desktop how big your pointer is, so tell them.
# The login script stops at any error, so this line must never fail or hang.
arc_size=$(timeout 3 gsettings get org.cinnamon.desktop.interface cursor-size 2>/dev/null) || arc_size=
case "$arc_size" in ''|0|*[!0-9]*) ;; *) export XCURSOR_SIZE="$arc_size" ;; esac
unset arc_size
{MARK[1]}
"""
XBLOCK_RE = re.compile(re.escape(MARK[0]) + r'.*?' + re.escape(MARK[1]) + r'\n?', re.S)


class Problem(Exception):
    """Something the user needs to know about; shown without a traceback."""


failures = []


def fail(what):
    failures.append(what)
    print('  FAILED ' + what)


def say(ok, what):
    print(('  ok     ' if ok else '  skip   ') + what)


def run(*cmd, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, **kw)
    except OSError as e:
        return subprocess.CompletedProcess(cmd, 127, '', str(e))


# ---------------------------------------------------------------- settings database

def quote(v):
    return "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"


def dread(key):
    r = run('dconf', 'read', key)
    if r.returncode:
        raise Problem(f'Could not read your desktop settings ({key}): {r.stderr.strip() or "dconf failed"}')
    return r.stdout.strip() or None


def dset(key, value):
    r = run('dconf', 'reset', key) if value is None else run('dconf', 'write', key, value)
    if r.returncode:
        fail(f'setting {key}: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "dconf failed"}')
    return not r.returncode


# ---------------------------------------------------------------- files

def write(path, text):
    if path.is_symlink():                                 # never write through a link into another theme
        path.unlink()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def remove(path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def share_file(src, dst):
    """One file under two names takes no extra space. Safe here: theme files are only ever replaced, never edited in place."""
    try:
        os.link(src, dst, follow_symlinks=False)
    except OSError:                                       # another disk, or a file system without links
        shutil.copy2(src, dst, follow_symlinks=False)


def replace_tree(src, dst, copy=shutil.copy2):
    """Copy beside the target first, so an interrupted copy never leaves half a theme in use."""
    tmp = dst.with_name(dst.name + '.arclight-new')
    remove(tmp)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, tmp, symlinks=True, copy_function=copy)      # pointers have many names for one file
    remove(dst)
    tmp.rename(dst)


def ini_parse(text):
    """Section -> its lines. Lines before the first section are kept under ''."""
    out, cur = {}, ''
    for line in text.splitlines():
        if line.startswith('['):
            cur = line.strip()
            out.setdefault(cur, [])
        elif line.strip():
            out.setdefault(cur, []).append(line)
    return out


def ini_text(sections):
    return '\n\n'.join('\n'.join(([s] if s else []) + lines) for s, lines in sections.items() if lines) + '\n'


def ini_key(line):
    return line.split('=', 1)[0].strip()


def whole(section):
    """Colour sections belong to the scheme as a whole; mixing two schemes key by key would look broken."""
    return section.startswith(('[Color', '[WM'))


def merge_ini(old, new):
    """Put our keys into an existing KDE/Qt settings file and leave everything else in it alone."""
    a = ini_parse(old)
    for sec, ours in ini_parse(new).items():
        keys = {ini_key(x) for x in ours}
        a[sec] = ours if whole(sec) else [x for x in a.get(sec, []) if ini_key(x) not in keys] + ours
    return ini_text(a)


def unmerge_ini(now, new, old):
    """The reverse: our keys go back to what they were, and anything saved since stays."""
    a, o = ini_parse(now), ini_parse(old)
    for sec, ours in ini_parse(new).items():
        keys = {ini_key(x) for x in ours}
        was = o.get(sec, [])
        a[sec] = was if whole(sec) else [x for x in a.get(sec, []) if ini_key(x) not in keys] + [x for x in was if ini_key(x) in keys]
    same = {s: sorted(v) for s, v in a.items() if v} == {s: sorted(v) for s, v in o.items() if v}
    return old if same else ini_text(a)


def merge_into(path, new):
    old = ''
    if path.is_file() and not path.is_symlink():
        old = path.read_text(encoding='utf-8', errors='surrogateescape')
    if path.is_symlink():
        path.unlink()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(merge_ini(old, new), encoding='utf-8', errors='surrogateescape')


# ---------------------------------------------------------------- VS Code settings (JSON with comments)

KEY = 'workbench.colorTheme'


def scan(text):
    """Find the top-level theme setting, skipping comments, strings and nested blocks.
    Returns (position after the opening brace, has other members, [(key start, value start, value end)])."""
    token = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|[{}\[\]]|[^\s{}\[\]"/]+|/|\s+|\ufeff', re.S)
    depth, brace, members, hits, pos, want = 0, None, False, [], 0, None
    while pos < len(text):
        m = token.match(text, pos)
        if not m:
            raise ValueError('not valid JSON')
        t, start, pos = m.group(0), pos, m.end()
        if t.isspace() or t.startswith(('//', '/*', '\ufeff')):
            continue
        if t in '{[':
            if t == '{' and depth == 0 and brace is None:
                brace = pos
            depth += 1
            want = None
        elif t in '}]':
            depth -= 1
        elif depth == 1 and t[0] == '"':
            if isinstance(want, tuple):
                hits.append((want[0], start, pos))
                want = None
            else:
                members = True
                want = start if json.loads(t) == KEY else None
        elif depth == 1 and want is not None and t == ':':
            want = (want,)
        else:
            want = None
    if depth:
        raise ValueError('not valid JSON')
    return brace, members, hits


def with_theme(text, value):
    """The same settings text with the theme set, or removed when value is None."""
    brace, members, hits = scan(text)
    nl = '\r\n' if '\r\n' in text else '\n'
    if value is None:
        if not hits:
            return text
        start, _, end = hits[-1]
        while start > brace and text[start - 1].isspace():
            start -= 1
        comma = re.match(r'\s*,', text[end:])
        return text[:start] + text[end + (comma.end() if comma else 0):]
    val = json.dumps(value, ensure_ascii=False)
    if hits:
        _, a, b = hits[-1]
        return text[:a] + val + text[b:]
    line = f'{nl}    "{KEY}": {val}'
    if brace is None:
        return text + '{' + line + nl + '}' + nl
    rest = text[brace:]
    return text[:brace] + line + (',' if members else '') + ('' if rest[:1].isspace() else nl) + rest


def read_settings(path):
    return path.read_bytes().decode('utf-8') if path.is_file() else None


def current_theme(text):
    hits = scan(text)[2]
    return json.loads(text[hits[-1][1]:hits[-1][2]]) if hits else None


def editors(accent, install):
    for cmd, path in EDITORS.items():
        if not (shutil.which(cmd) and path.parent.is_dir()):
            continue
        if install:
            r = run(cmd, '--install-extension', str(SHARE / 'config/vscode/arclight.vsix'), '--force')
            if r.returncode:
                say(False, f'{cmd}: extension not installed ({r.stderr.strip()[:90]})')
                continue
        try:
            text = read_settings(path) or ''
            path.write_bytes(with_theme(text, EDITOR_NAMES[accent]).encode('utf-8'))
            say(True, f'{cmd} editor theme')
        except (ValueError, OSError) as e:
            say(False, f'{cmd}: {path} left alone ({e})')


def undo_editors(saved):
    for cmd, was in saved.items():
        path = EDITORS[cmd]
        try:
            text = read_settings(path)
            if text is not None:
                if isinstance(was, dict):
                    old = was['text']
                    ours = [with_theme(old or '', n) for n in EDITOR_NAMES.values()]
                    if text in ours:                      # untouched since: put the exact original back
                        path.write_bytes(old.encode('utf-8')) if old is not None else path.unlink()
                    elif current_theme(text) in EDITOR_NAMES.values():
                        path.write_bytes(with_theme(text, was['theme']).encode('utf-8'))
                else:                                     # backup made by the first release
                    new = with_theme(text, was)
                    path.unlink() if was is None and not new.strip('{} \r\n') else path.write_bytes(new.encode('utf-8'))
        except (ValueError, OSError) as e:
            say(False, f'{cmd}: {path} left alone ({e})')
        if shutil.which(cmd):
            run(cmd, '--uninstall-extension', 'local.arclight')


# ---------------------------------------------------------------- backup

def scheme_dirs():
    """KDE apps look a colour scheme up by name; sandboxed ones can only see their own data folder."""
    ids = run('flatpak', 'list', '--app', '--columns=application').stdout.split() if shutil.which('flatpak') else []
    return [HOME / '.local/share/color-schemes'] + [HOME / '.var/app' / i / 'data/color-schemes' for i in ids if i.startswith('org.kde.')]


def missing_dirs():
    """Folders we are about to create, so undo can take the empty ones away again."""
    out = set()
    for f in [*FILES, AUTOSTART, COMMAND, THEMES / 'x', ICONS / 'x', SHARE, *(d / 'x' for d in scheme_dirs())]:
        for d in f.parents:
            if d == HOME or HOME not in d.parents:
                break
            if not d.exists():
                out.add(str(d))
    return sorted(out, key=len, reverse=True)


def backup():
    """Recorded once, before the first change. Applying again never overwrites your original look."""
    if BACKUP.exists():
        st = load_backup()
        new = {k: dread(k) for k in KEYS if k not in st['keys']}
        if new:                                           # settings that only later versions change; still untouched here
            st['keys'] |= new
            save_backup(st)
        return
    made, keys = missing_dirs(), {k: dread(k) for k in KEYS}
    KEEP.mkdir(parents=True, exist_ok=True)
    st = dict(time=time.strftime('%Y-%m-%d %H:%M'), keys=keys, files={}, editors={}, made=made)
    for i, f in enumerate(FILES):
        if f.is_symlink():
            st['files'][str(f)] = ['link', os.readlink(f)]
        elif f.is_file():
            shutil.copy2(f, KEEP / str(i))
            st['files'][str(f)] = ['file', str(i)]
        elif f.is_dir():
            shutil.copytree(f, KEEP / str(i), dirs_exist_ok=True)
            st['files'][str(f)] = ['dir', str(i)]
        else:
            st['files'][str(f)] = ['none', '']
    for cmd, path in EDITORS.items():
        try:
            text = read_settings(path)
            st['editors'][cmd] = dict(text=text, theme=current_theme(text) if text else None)
        except (ValueError, OSError):
            pass                                          # unreadable settings are never edited, so nothing to save
    st['xsession'] = XSESSION.read_bytes().decode('utf-8', 'surrogateescape') if XSESSION.exists() else None
    save_backup(st)
    print(f'  saved your current look to {BACKUP}')


def save_backup(st):
    tmp = BACKUP.with_suffix('.tmp')
    tmp.write_text(json.dumps(st, indent=1), encoding='utf-8')
    tmp.rename(BACKUP)


def load_backup():
    try:
        st = json.loads(BACKUP.read_text(encoding='utf-8'))
        st['keys'], st['files'], st['editors'], st['time']
        return st
    except (ValueError, KeyError, TypeError) as e:
        raise Problem(f'The backup of your previous look is damaged, so nothing was changed.\n'
                      f'File: {BACKUP} ({e})\nYou can pick another theme in System Settings > Themes.') from e


# ---------------------------------------------------------------- apply

def qt_font(key):
    """Your own desktop font in the form Qt expects, so Qt apps use the same one as everything else."""
    v = run('gsettings', 'get', 'org.gnome.desktop.interface', key).stdout.strip().strip("'")
    m = re.match(r'(.+?) (\d+(?:\.\d+)?)$', v)
    family, size = m.groups() if m else ('Ubuntu', '12')
    return f'{family},{size},-1,5,50,0,0,0,0,0'


def qt_path(p):
    """QSettings files are Latin-1 with \\x escapes; a hex digit right after an escape must be escaped too."""
    out, after = '', False
    for c in str(p):
        esc = ord(c) > 126 or (after and c in '0123456789abcdefABCDEF')
        out += f'\\x{ord(c):x}' if esc else '\\' + c if c in '\\"' else c
        after = esc
    return f'"{out}"'


def terminal(accent):
    schema = 'org.gnome.Terminal.ProfilesList'
    out = run('gsettings', 'get', schema, 'list')
    if out.returncode:
        return say(False, 'GNOME Terminal is not installed')
    uuid = r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
    ids = re.findall(uuid, out.stdout)
    cur = re.findall(uuid, run('gsettings', 'get', schema, 'default').stdout)
    if cur and cur[0] != PROFILE:                         # keep your font, size and spacing; change colours only
        run('dconf', 'load', f'{TERM}:{PROFILE}/', input=run('dconf', 'dump', f'{TERM}:{cur[0]}/').stdout)
    t = json.loads((SHARE / 'config/terminal.json').read_text())[NAMES[accent]]
    values = {'visible-name': quote('Arclight'), 'use-theme-colors': 'false', 'bold-is-bright': 'false', 'cursor-colors-set': 'true',
              'background-color': quote(t['background']), 'foreground-color': quote(t['foreground']),
              'cursor-background-color': quote(t['cursor']), 'cursor-foreground-color': quote(t['background']),
              'palette': '[' + ', '.join(quote(c) for c in t['palette']) + ']'}
    done = [dset(f'{TERM}:{PROFILE}/{k}', v) for k, v in values.items()]
    done.append(dset(TERM_FRAME, quote('light') if accent.endswith(LIGHT) else load_backup()['keys'].get(TERM_FRAME)))      # its title bar has a setting of its own
    done += [dset(TERM + 'list', id_list(dict.fromkeys(ids + [PROFILE]))), dset(TERM + 'default', quote(PROFILE))]
    if all(done):
        say(True, 'terminal (an "Arclight" profile; your own profiles are kept)')


def id_list(ids):
    return '[' + ', '.join(quote(i) for i in ids) + ']'


def install():
    if SRC.resolve() != SHARE.resolve():
        for d in PARTS:
            replace_tree(SRC / d, SHARE / d)
        for f in ('arclight.py', 'appicons.py'):
            shutil.copy2(SELF / f, SHARE / f)
    (SHARE / 'arclight.py').chmod(0o755)
    for n in NAMES.values():
        replace_tree(SHARE / 'themes' / n, THEMES / n, share_file)
        replace_tree(SHARE / 'icons' / n, ICONS / n, share_file)
        run('gtk-update-icon-cache', '-qf', str(ICONS / n))
        link = POINTERS / n
        if link.is_symlink() or not link.exists():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.unlink(missing_ok=True)
            link.symlink_to(Path('../.local/share/icons') / n)
        else:
            say(False, f'{link} is a folder of your own, so the pointer may not change')
    if owns_command() or not os.path.lexists(COMMAND):
        COMMAND.parent.mkdir(parents=True, exist_ok=True)
        COMMAND.unlink(missing_ok=True)
        COMMAND.symlink_to(SHARE / 'arclight.py')
    else:
        say(False, f'{COMMAND} is another program, so use {SHARE}/arclight.py instead')


def owns_command():
    return COMMAND.is_symlink() and Path(os.readlink(COMMAND)) == SHARE / 'arclight.py'


def ini_files(accent):
    """The settings files we share with other programs, and what we put in them."""
    n = NAMES[accent]
    out = {CFG / 'kdeglobals': (SHARE / f'config/kde/{n}.colors').read_text()}
    for v in '56':
        out[CFG / f'qt{v}ct/qt{v}ct.conf'] = (
            f'[Appearance]\ncolor_scheme_path={qt_path(SHARE / "config/qtct" / (n + ".conf"))}\ncustom_palette=true\n'
            f'icon_theme={n}\nstandard_dialogs=gtk3\nstyle=Fusion\n\n'
            f'[Fonts]\nfixed="{qt_font("monospace-font-name")}"\ngeneral="{qt_font("font-name")}"\n')
    return out


def write_configs(accent):
    n = NAMES[accent]
    write(CFG / 'gtk-4.0/gtk.css', (SHARE / f'config/gtk-4.0/{n}.css').read_text())
    for x in ('gtk-dark.css', 'assets'):                  # links left by earlier themes; they are in the backup
        if (CFG / 'gtk-4.0' / x).is_symlink():
            (CFG / 'gtk-4.0' / x).unlink()
    for path, text in ini_files(accent).items():
        merge_into(path, text)
    for d in scheme_dirs():
        for x in NAMES.values():
            write(d / f'{x}.colors', (SHARE / f'config/kde/{x}.colors').read_text())
    old = XSESSION.read_bytes().decode('utf-8', 'surrogateescape') if XSESSION.exists() else ''
    if MARK[0] in old:                                    # refresh a block written by an earlier version, where it stands
        text = XBLOCK_RE.sub(lambda m: XBLOCK, old)
    else:
        text = old + ('\n' if old and not old.endswith('\n') else '') + XBLOCK
    XSESSION.write_bytes(text.encode('utf-8', 'surrogateescape'))
    for f in CURSOR_FILES:                                # for programs that never ask the desktop which pointer to use
        write(f, f'[icon theme]\nInherits={n}\n')
    say(True, 'GTK 4, Flatpak, KDE and Qt colours')


# ---------------------------------------------------------------- app icons

def icon_style():
    f = SHARE / 'icon-style'
    style = f.read_text().strip() if f.is_file() else ''
    return style if style in appicons.STYLES else 'lit'


def app_icons(accent, style=None):
    """Icons for every installed app, in one of the styles. Made here from the apps' own logos; see appicons.py."""
    if not appicons:
        raise Problem('appicons.py is missing. Run ./install.sh from the Arclight folder again.')
    style = style or icon_style()
    theme = f'{NAMES[accent]}-Apps'
    known = dict(x.split('=', 1) for x in (SHARE / 'config/app-icons.txt').read_text().splitlines() if '=' in x and x[0] != '#')
    symbols, logos, changed = appicons.make(ICONS / theme, style, accent, SHARE / 'app-icons', known)
    (SHARE / 'icon-style').write_text(style)
    if changed:
        run('gtk-update-icon-cache', '-qf', str(ICONS / theme))
        for key in (IFACE + 'icon-theme', GIFACE + 'icon-theme'):
            if dread(key) == quote(NAMES[accent]):        # open programs only look again when the name changes
                dset(key, quote('Papirus-Dark'))
                dset(key, quote(NAMES[accent]))
    what = f'{logos} apps, original logos' if style == 'plain' else f'{logos} apps and {symbols} system names, style "{style}"'
    say(True, f'app icons: {what}' + ('' if changed else ' (up to date)'))


def icons_at_login():
    """Apps you install later get theirs at the next login."""
    path = re.sub(r'(["`$\\\\])', r'\\\\\1', str(SHARE / 'arclight.py')).replace('%', '%%')
    write(AUTOSTART, f'[Desktop Entry]\nType=Application\nName=Arclight icons\nComment=Matches the icons of newly installed apps\nExec=python3 "{path}" icons\nNoDisplay=true\nX-GNOME-Autostart-Delay=10\n')


def publish_pointer_size():
    """Apps that load the pointer themselves (VLC, winit apps, Flatpaks) look for its size here. This makes it right for apps
    opened from now on; ~/.xsessionrc does the same at the next login. Your size is only passed on, never changed."""
    size = run('gsettings', 'get', 'org.cinnamon.desktop.interface', 'cursor-size').stdout.strip()
    if size.isdigit() and int(size) and os.environ.get('DISPLAY'):
        run('xrdb', '-merge', '-nocpp', input=f'Xcursor.size: {size}\n')


def apply(accent, full=True):
    if full:
        gone = [str(SRC / d / n) for d in ('themes', 'icons') for n in NAMES.values() if not (SRC / d / n).is_dir()]
        gone += [str(SRC / d) for d in PARTS if not (SRC / d).is_dir()] + ([] if appicons else ['appicons.py'])
        if gone:
            raise Problem('Theme files are missing, so nothing was changed. Missing: ' + ', '.join(gone[:3]) + '\nRun: python3 src/build_all.py')
        backup()
        install()
    n = NAMES[accent]
    write_configs(accent)
    app_icons(accent)
    icons_at_login()
    same_name = dread(SHELL_THEME) == quote(n)
    values = {i + k: quote(n) for i in (IFACE, GIFACE) for k in ('gtk-theme', 'icon-theme', 'cursor-theme')}
    scheme = quote('prefer-light' if accent.endswith(LIGHT) else 'prefer-dark')
    values |= {GIFACE + 'color-scheme': scheme, PORTAL + 'color-scheme': scheme,
               PORTAL + 'accent-rgb': quote(ACCENT_RGB[accent]), WM_THEME: quote(n), SHELL_THEME: quote(n)}
    if all([dset(k, v) for k, v in values.items()]):
        say(True, 'windows, apps, icons, pointer and Cinnamon')
    stuck = [f for f in (CFG / 'gtk-3.0/settings.ini', CFG / 'gtk-4.0/settings.ini') if f.is_file() and re.search(r'(?m)^\s*gtk-application-prefer-dark-theme\s*=\s*(1|true)', f.read_text(errors='replace'))]
    if accent.endswith(LIGHT) and stuck:
        say(False, f'some apps stay dark, because {stuck[0]} says gtk-application-prefer-dark-theme. Remove that line to change it')
    publish_pointer_size()
    if same_name:                                         # same name, new files: Cinnamon has to be told
        run('gdbus', 'call', '--session', '--timeout', '3', '--dest', 'org.Cinnamon', '--object-path', '/org/Cinnamon', '--method', 'org.Cinnamon.ReloadTheme')
    wall = dread(WALL + 'picture-uri') or ''
    if (SHARE / 'accent').exists() and '/arclight/backgrounds/Arclight' not in wall:
        say(False, 'wallpaper: you chose your own, so it stays')
    elif all([dset(WALL + 'picture-options', quote('zoom')), dset(WALL + 'picture-uri', quote((SHARE / f'backgrounds/{n}.jpg').as_uri()))]):
        say(True, 'wallpaper on every monitor')
    terminal(accent)
    editors(accent, install=full)
    (SHARE / 'accent').write_text(accent)
    if full and auto_times():
        auto(())


# ---------------------------------------------------------------- comfort

def comfort(on):
    values = {NIGHT + 'night-light-enabled': 'true' if on else 'false'}
    if on:
        values |= {NIGHT + 'night-light-schedule-mode': quote('auto'), NIGHT + 'night-light-temperature': 'uint32 5000'}
    if all([dset(k, v) for k, v in values.items()]):
        say(True, 'evening warmth ' + ('on: 5000 K from sunset to sunrise' if on else 'off'))


def schedule(name, what, command='', when=''):
    """Start a timer in your own account, or remove it when there is no command. Returns whether it worked."""
    service, timer = UNIT / f'arclight-{name}.service', UNIT / f'arclight-{name}.timer'
    worked = True
    if command:
        path = str(SHARE / 'arclight.py').replace('%', '%%')
        write(service, f'[Unit]\nDescription=Arclight {what}\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/python3 "{path}" {command}\n')
        write(timer, f'[Unit]\nDescription=Arclight {what}\n\n[Timer]\n{when}\n[Install]\nWantedBy=timers.target\n')
        steps = [('daemon-reload',), ('enable', timer.name), ('restart', timer.name)]      # restart, so that new times count at once
    else:
        steps = [('disable', '--now', timer.name)] if timer.exists() else []
    for s in steps:
        r = run('systemctl', '--user', *s)
        if r.returncode:
            fail(f'{what}: {r.stderr.strip()[:120]}')
            worked = False
            break
    if not command or not worked:
        had = service.exists() or timer.exists()
        remove(service)
        remove(timer)
        remove(UNIT / 'timers.target.wants' / timer.name)
        if had:
            run('systemctl', '--user', 'daemon-reload')
        stamps = HOME / '.local/share/systemd/timers'
        remove(stamps / f'stamp-{timer.name}')            # where systemd notes when a timer last ran
        for d in (UNIT / 'timers.target.wants', UNIT, UNIT.parent, stamps, stamps.parent):
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    return worked


def breaks(on):
    if schedule('break', 'eye-break reminder', '_break' if on else '', 'OnActiveSec=20min\nOnUnitActiveSec=20min\n'):
        say(True, 'eye-break reminder ' + ('every 20 minutes, silent in full screen' if on else 'off'))


# ---------------------------------------------------------------- light by day, dark by night

AUTO = SHARE / 'auto'                                     # holds the two times while automatic switching is on


def auto_times():
    try:
        day, night = AUTO.read_text().split()
        return day, night
    except (OSError, ValueError):
        return None


def due(accent):
    """The look for this moment: the same accent, light or dark by the clock. Without automatic switching, the look as it is."""
    times, now = auto_times(), time.strftime('%H:%M')
    if not times:
        return accent
    day, night = times
    light = day <= now < night if day < night else now >= day or now < night      # the second for people who are up at night
    return accent.removesuffix(LIGHT) + LIGHT * light


def valid_times(a):
    return len(a) in (0, 2) and all(re.fullmatch(r'([01]?\d|2[0-3]):[0-5]\d', x) for x in a) and len({x.zfill(5) for x in a}) == len(a)


def auto(times):
    """Persistent: a switch missed while the computer was off or asleep is made up for as soon as it is back."""
    day, night = [x.zfill(5) for x in times] or auto_times() or ('07:00', '19:00')
    write(AUTO, f'{day} {night}\n')
    if not schedule('mode', 'light and dark by the clock', '_auto', f'OnCalendar=*-*-* {day}:00\nOnCalendar=*-*-* {night}:00\nAccuracySec=1s\nPersistent=true\n'):
        remove(AUTO)
        return
    say(True, f'automatic: light from {day} to {night}, dark otherwise')


def mode(which, *times):
    if which == 'auto':
        auto(times)
        if auto_times():
            switch_if_due()
        return
    if auto_times():                                      # you decided, so the clock no longer does
        remove(AUTO)
        if schedule('mode', 'light and dark by the clock'):
            say(True, 'automatic switching off')
    apply(current_accent().removesuffix(LIGHT) + LIGHT * (which == 'light'), full=False)


def switch_if_due():
    if due(current_accent()) != current_accent():
        apply(due(current_accent()), full=False)


def break_now():
    w = re.search(r'0x[0-9a-f]+', run('xprop', '-root', '_NET_ACTIVE_WINDOW').stdout)
    if w and 'FULLSCREEN' in run('xprop', '-id', w.group(0), '_NET_WM_STATE').stdout:
        return
    if re.search(r'\bis active', run('cinnamon-screensaver-command', '-q').stdout):
        return
    r = run('notify-send', '-u', 'low', '-t', '15000', '-i', 'weather-clear-symbolic', 'Rest your eyes', 'Look at something far away for 20 seconds.')
    if r.returncode:
        raise Problem('Could not show the reminder: ' + r.stderr.strip())


# ---------------------------------------------------------------- undo and status

def undo():
    st = load_backup()
    if (UNIT / 'arclight-break.timer').exists():
        breaks(False)
    if (UNIT / 'arclight-mode.timer').exists():
        schedule('mode', 'light and dark by the clock')
    ids = re.findall(r"'([^']+)'", dread(TERM + 'list') or '')
    mine = [i for i in ids if i != PROFILE]
    was = re.findall(r"'([^']+)'", st['keys'].get(TERM + 'list') or '')
    default = dread(TERM + 'default')
    for k, v in st['keys'].items():
        if k == TERM + 'list' and was != mine and (was or len(mine) > 1):
            v = id_list(mine)                             # keep profiles you made after applying
        if k == TERM + 'default' and default not in (None, quote(PROFILE)):
            v = default                                   # you chose another default since
        dset(k, v)
    run('dconf', 'reset', '-f', f'{TERM}:{PROFILE}/')
    try:
        shared = ini_files(current_accent())
    except OSError:                                       # our own files are gone; the plain restore below still works
        shared = {}
    for f, (kind, v) in st['files'].items():
        p = Path(f)
        if p in shared and kind in ('none', 'file') and p.is_file() and not p.is_symlink():
            now, old = p.read_text(encoding='utf-8', errors='surrogateescape'), (KEEP / v).read_text(encoding='utf-8', errors='surrogateescape') if v else ''
            text = unmerge_ini(now, shared[p], old)
            if text != old and text.strip():              # another program saved settings here since; keep those
                p.write_text(text, encoding='utf-8', errors='surrogateescape')
                continue
        if p.is_symlink() or p.is_file() or kind == 'dir':
            remove(p)
        if kind == 'none':
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        if kind == 'link':
            p.symlink_to(v)
        elif kind == 'file':
            shutil.copy2(KEEP / v, p)
        elif kind == 'dir':
            shutil.copytree(KEEP / v, p)
    if XSESSION.exists():
        now, old = XSESSION.read_bytes().decode('utf-8', 'surrogateescape'), st.get('xsession')
        if old is not None and now == old + ('\n' if old and not old.endswith('\n') else '') + XBLOCK:
            now = old
        else:
            now = XBLOCK_RE.sub('', now)
        if old is None and not now.strip():
            XSESSION.unlink()
        else:
            XSESSION.write_bytes(now.encode('utf-8', 'surrogateescape'))
    undo_editors(st['editors'])
    for d in scheme_dirs():
        for n in NAMES.values():
            remove(d / f'{n}.colors')
    if failures:
        raise Problem(f'Some settings could not be restored. Your saved look is still in {BACKUP}; run "arclight undo" again.')
    for d in (THEMES, ICONS):
        for n in NAMES.values():
            remove(d / n)
            remove(d / f'{n}.arclight-new')
    for n in NAMES.values():
        remove(ICONS / f'{n}-Apps')
        remove(ICONS / f'{n}-Apps.arclight-new')
    remove(AUTOSTART)
    for n in NAMES.values():
        if (POINTERS / n).is_symlink():
            (POINTERS / n).unlink()
    if owns_command():
        COMMAND.unlink()
    remove(SHARE)
    for d in [*st.get('made', []), *map(str, scheme_dirs()), str(CFG / 'qt5ct'), str(CFG / 'qt6ct')]:
        if os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
    print('  Your previous look is back.')


def status():
    if not BACKUP.exists():
        print('Arclight is not applied.')
        return 1
    accent = current_accent()
    n = NAMES[accent]
    text = lambda p: p.read_text(errors='replace') if p.is_file() and not p.is_symlink() else ''
    checks = [(k.strip('/').replace('/', '.'), dread(k) == quote(n)) for k in (IFACE + 'gtk-theme', IFACE + 'icon-theme', IFACE + 'cursor-theme', SHELL_THEME, WM_THEME)]
    checks += [('GTK 4 colours', ACCENT_RGB[accent] in text(CFG / 'gtk-4.0/gtk.css')), ('KDE colours', f'Name={n}\n' in text(CFG / 'kdeglobals')),
               ('theme files', (THEMES / n / 'index.theme').is_file() and (ICONS / n / 'index.theme').is_file() and (POINTERS / n / 'cursors/left_ptr').is_file())]
    if auto_times():
        checks.append(('automatic: light from {} to {}'.format(*auto_times()), not run('systemctl', '--user', 'is-active', 'arclight-mode.timer').returncode))
    print(f"{n}. Original look saved {load_backup()['time']}.")
    for what, ok in checks:
        print(('  ok       ' if ok else '  CHANGED  ') + what)
    for what, f in (('Qt app plugin', '/usr/bin/qt6ct'), ('admin apps and login', f'/usr/share/icons/{n}-Apps')):
        print('  ok       ' + what if Path(f).exists() else f'  not yet  {what}  (run ./install.sh)')
    if not all(ok for _, ok in checks):
        print("Something else changed the theme. Run 'arclight repair'.")
        return 1
    return 0


def current_accent():
    f = SHARE / 'accent'
    a = f.read_text().strip() if f.is_file() else ''
    return a if a in NAMES else 'arc'


USAGE = """arclight apply            install and switch everything (saves your current look first)
arclight mode light|dark  light or dark, in the same accent
arclight mode auto        light from 07:00 to 19:00, dark otherwise; or give your own times: mode auto 06:30 18:00
arclight accent COLOUR    arc (cyan), ember (amber), fern (green), iris (violet), rose (pink) or cobalt (blue)
arclight comfort on|off   slightly warmer screen at night (off unless you turn it on)
arclight breaks on|off    20-second eye break every 20 minutes
arclight icons STYLE      app icons: lit (own colours), one (accent colour), full (full colours) or plain (no tiles)
arclight icons            icons for apps you just installed (also runs at every login)
arclight status           check that every part still matches
arclight repair           put every part back in step
arclight undo             restore exactly what you had before"""


def main(args):
    if args in (['-h'], ['--help'], ['help'], []):
        print(USAGE)
        return 0
    if os.geteuid() == 0:
        raise Problem('Run this as yourself, not with sudo.')
    onoff = (['on'], ['off'])
    actions = {'apply': (lambda a: a == [], lambda a: apply(due(current_accent()))),
               'repair': (lambda a: a == [], lambda a: apply(due(current_accent()))),
               'accent': (lambda a: len(a) == 1 and a[0] in ACCENTS, lambda a: apply(due(a[0] + LIGHT * current_accent().endswith(LIGHT)), full=False)),
               'mode': (lambda a: a in (['light'], ['dark']) or a[:1] == ['auto'] and valid_times(a[1:]), lambda a: mode(*a)),
               'comfort': (lambda a: a in onoff, lambda a: comfort(a == ['on'])),
               'breaks': (lambda a: a in onoff, lambda a: breaks(a == ['on'])),
               'icons': (lambda a: len(a) < 2 and all(not appicons or x in appicons.STYLES for x in a), lambda a: app_icons(current_accent(), *a)),
               'undo': (lambda a: a == [], lambda a: undo()),
               'status': (lambda a: a == [], lambda a: status()),
               '_auto': (lambda a: a == [], lambda a: switch_if_due()),
               '_break': (lambda a: a == [], lambda a: break_now())}
    cmd, rest = args[0], args[1:]
    if cmd not in actions or not actions[cmd][0](rest):
        print(f"Not understood: arclight {' '.join(args)}\n\n{USAGE}", file=sys.stderr)
        return 2
    if cmd not in ('apply', 'status') and not BACKUP.exists():
        raise Problem("Arclight has not been applied yet. Run 'apply' first.")
    lock = os.open(HOME, os.O_RDONLY)                     # a lock on your home folder itself, so no lock file is left anywhere
    try:
        if cmd not in ('status', '_break'):
            fcntl.flock(lock, fcntl.LOCK_EX)              # two at once would trip over each other's files
        code = actions[cmd][1](rest) or 0
    finally:
        os.close(lock)
    if failures:
        raise Problem(f'{len(failures)} part(s) failed, listed above. Your saved look is safe; "arclight undo" still works.')
    if cmd in ('apply', 'repair'):
        print("Done. 'arclight undo' puts everything back.")
    return code


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except Problem as e:
        sys.exit(str(e))
    except OSError as e:
        sys.exit(f'Stopped: {e}\nIf Arclight was partly applied, "arclight undo" restores your saved look.')
