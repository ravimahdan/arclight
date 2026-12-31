#!/usr/bin/env python3
"""Black-box tests of arclight.py. Each test gets its own throwaway HOME, settings database and bus; nothing touches the real account.
   Run: python3 tests/test_cli.py [name ...]      ARC_CLI=/path/arclight.py tests another copy."""
import concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile, time, traceback
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; CLI = Path(os.environ.get('ARC_CLI', ROOT / 'arclight.py'))
TERM = '/org/gnome/terminal/legacy/profiles:/'; PROFILE = 'a7c11947-5c4d-4a8e-9f00-a7c119470001'

def strip_jsonc(t):
    """Independent JSONC reader, so the tests don't trust the code they are testing."""
    o, i, s = '', 0, False
    while i < len(t):
        c = t[i]
        if s:
            o += c
            if c == '\\': o += t[i + 1]; i += 1
            elif c == '"': s = False
        elif c == '"': s = True; o += c
        elif t.startswith('//', i): i = (t + '\n').index('\n', i) - 1
        elif t.startswith('/*', i): i = t.index('*/', i) + 1
        else: o += c
        i += 1
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', o))

class Env:
    def __init__(self, home='home'):
        self.top = Path(tempfile.mkdtemp(prefix='arc-')); self.h = self.top / home; self.bin = self.top / 'bin'; self.rt = self.top / 'rt'
        for d in (self.h, self.bin, self.rt): d.mkdir(mode=0o700)
        self.stub('code', 'exit 0'); self.stub('codium', 'exit 0'); self.stub('systemctl', 'exit 0'); self.stub('flatpak', 'echo org.kde.fake; echo org.other.App')
        (self.h / '.config').mkdir()
    def stub(self, n, body): p = self.bin / n; p.write_text('#!/bin/bash\n' + body + '\n'); p.chmod(0o755)
    def env(self): return dict(PATH=f'{self.bin}:/usr/bin:/bin', HOME=str(self.h), USER='t', XDG_RUNTIME_DIR=str(self.rt), LANG='C.UTF-8')
    def run(self, *a, cli=None): return subprocess.run(['dbus-run-session', '--', 'python3', str(cli or CLI), *a], env=self.env(), capture_output=True, text=True, timeout=50)
    def dconf(self, *a, input=None): r = subprocess.run(['dbus-run-session', '--', '/usr/bin/dconf', *a], env=self.env(), capture_output=True, text=True, input=input); assert r.returncode == 0, r.stderr; return r.stdout.strip()
    def file(self, p, t): p = self.h / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(t if isinstance(t, bytes) else t.encode()); return p
    def snap(self):
        o = {}
        for d, ds, fs in os.walk(self.h):
            for n in ds + fs:
                p = Path(d) / n; r = str(p.relative_to(self.h))
                if r.startswith(('.config/dconf', '.cache')): continue
                o[r] = 'link ' + os.readlink(p) if p.is_symlink() else 'dir' if p.is_dir() else p.read_bytes()
        return o, self.dconf('dump', '/')
    def close(self): shutil.rmtree(self.top, ignore_errors=True)
def ok(r): assert r.returncode == 0, (r.stdout + r.stderr)[-600:]
def clean(r): assert 'Traceback' not in r.stderr, r.stderr[-400:]
def diff(a, b): return {k: (a[0].get(k, '-'), b[0].get(k, '-')) for k in a[0].keys() | b[0].keys() if a[0].get(k) != b[0].get(k)}, a[1] != b[1]
def same(a, b): d = diff(a, b); assert d == ({}, False), str(d)[:500]
def refused(r, *words): clean(r); assert r.returncode != 0, 'exit code 0: ' + r.stdout[-200:]; out = (r.stdout + r.stderr).lower(); assert any(w in out for w in words), out[-300:]

# ---- workflows
def test_apply_status_undo_restores_everything(e):
    e.file('.config/gtk-4.0/other.css', 'x'); (e.h / '.config/gtk-4.0/gtk.css').symlink_to('/nowhere/gtk.css'); e.dconf('write', '/org/cinnamon/theme/name', "'Old'")
    a = e.snap(); ok(e.run('apply')); s = e.run('status'); ok(s); assert 'CHANGED' not in s.stdout; ok(e.run('undo')); same(a, e.snap())
FRAME = '/org/gnome/terminal/legacy/theme-variant'
def _is(e, name, light, rgb):
    """Every part of the desktop is in this look."""
    get = lambda k: e.dconf('read', k)
    for i in ('cinnamon', 'gnome'):
        for k in ('gtk-theme', 'icon-theme', 'cursor-theme'): assert get(f'/org/{i}/desktop/interface/{k}') == f"'{name}'", (name, i, k)
    for k in ('/org/cinnamon/theme/name', '/org/cinnamon/desktop/wm/preferences/theme'): assert get(k) == f"'{name}'"
    for k in ('/org/gnome/desktop/interface/color-scheme', '/org/x/apps/portal/color-scheme'): assert get(k) == ("'prefer-light'" if light else "'prefer-dark'")
    assert get('/org/x/apps/portal/accent-rgb') == f"'{rgb}'" and f'/{name}.jpg' in get('/org/cinnamon/desktop/background/picture-uri'); c = e.h / '.config'
    assert rgb in (c / 'gtk-4.0/gtk.css').read_text() and f'Name={name}\n' in (c / 'kdeglobals').read_text() and all(f'/{name}.conf' in (c / f'qt{v}ct/qt{v}ct.conf').read_text() for v in '56')
    bg = get(f'{TERM}:{PROFILE}/background-color').strip("'"); assert (int(bg[1:3], 16) > 200) == light, bg; assert (get(FRAME) == "'light'") == light
    assert (e.h / f'.local/share/icons/{name}-Apps/index.theme').is_file() and (e.h / f'.icons/{name}/cursors/left_ptr').is_file() and Path(e.h / f'.themes/{name}/gtk-3.0/gtk.css').is_file(); ok(e.run('status'))
DARK = {'arc': '#5cc4d8', 'ember': '#e0ab66', 'fern': '#69c287', 'iris': '#bb9cf1', 'rose': '#ea90b4', 'cobalt': '#84acf1'}; PALE = {'arc': '#0f6b80', 'ember': '#885716', 'fern': '#256f3e', 'iris': '#734aba', 'rose': '#aa3664', 'cobalt': '#2b5fb7'}
def _name(a, light): return 'Arclight' + ('' if a == 'arc' else '-' + a.title()) + '-Light' * light
def test_every_dark_look(e):
    a = e.snap(); ok(e.run('apply'))
    for x, rgb in DARK.items(): ok(e.run('accent', x)); _is(e, _name(x, False), False, rgb)
    ok(e.run('undo')); same(a, e.snap())
def test_every_light_look(e):
    a = e.snap(); ok(e.run('apply')); ok(e.run('mode', 'light'))
    for x, rgb in PALE.items(): ok(e.run('accent', x)); _is(e, _name(x, True), True, rgb)
    ok(e.run('undo')); same(a, e.snap())
def test_mode_and_accent_are_remembered(e):
    ok(e.run('apply')); ok(e.run('accent', 'rose')); ok(e.run('mode', 'light')); _is(e, 'Arclight-Rose-Light', True, PALE['rose']); ok(e.run('repair')); ok(e.run('apply')); _is(e, 'Arclight-Rose-Light', True, PALE['rose']); ok(e.run('mode', 'light')); ok(e.run('mode', 'dark')); _is(e, 'Arclight-Rose', False, DARK['rose'])
    for a in (['mode'], ['mode', 'grey'], ['mode', 'light', 'dark'], ['accent', 'rose-light'], ['accent', 'pink'], ['accent']): r = e.run(*a); clean(r); assert r.returncode == 2, a
    _is(e, 'Arclight-Rose', False, DARK['rose'])
def _clock(minutes): return time.strftime('%H:%M', time.localtime(time.time() + 60 * minutes))
def _light(e): return e.dconf('read', '/org/cinnamon/theme/name').endswith("-Light'")
def test_auto_follows_the_clock(e):
    a = e.snap(); ok(e.run('apply')); ok(e.run('accent', 'iris')); assert not (e.h / '.config/systemd').exists(); r = e.run('mode', 'auto', _clock(-90), _clock(90)); ok(r); _is(e, 'Arclight-Iris-Light', True, PALE['iris'])
    ok(e.run('mode', 'auto', _clock(60), _clock(120))); _is(e, 'Arclight-Iris', False, DARK['iris']); ok(e.run('mode', 'auto', _clock(-120), _clock(-60))); assert not _light(e)
    f = e.h / '.local/share/arclight/auto'; f.write_text(f'{_clock(-30)} {_clock(30)}'); r = e.run('_auto'); ok(r); assert _light(e); r = e.run('_auto'); ok(r); assert r.stdout == ''
    ok(e.run('accent', 'rose')); _is(e, 'Arclight-Rose-Light', True, PALE['rose']); f.write_text(f'{_clock(30)} {_clock(60)}'); ok(e.run('repair')); _is(e, 'Arclight-Rose', False, DARK['rose']); assert 'automatic: light from' in e.run('status').stdout; ok(e.run('undo')); same(a, e.snap())
def test_choosing_light_or_dark_ends_auto(e):
    ok(e.run('apply')); ok(e.run('mode', 'auto')); u = e.h / '.config/systemd/user'; t = (u / 'arclight-mode.timer').read_text(); assert '07:00:00' in t and '19:00:00' in t and 'Persistent=true' in t; ok(e.run('mode', 'auto', '6:30', '18:05')); ok(e.run('mode', 'auto')); t = (u / 'arclight-mode.timer').read_text(); assert '06:30:00' in t and '18:05:00' in t
    r = e.run('mode', 'light'); ok(r); assert 'automatic switching off' in r.stdout and _light(e) and not u.exists() and not (e.h / '.local/share/arclight/auto').exists(); ok(e.run('mode', 'dark')); r = e.run('_auto'); ok(r); assert not _light(e) and 'automatic' not in e.run('status').stdout
def test_auto_and_breaks_do_not_disturb_each_other(e): ok(e.run('apply')); ok(e.run('mode', 'auto')); ok(e.run('breaks', 'on')); ok(e.run('mode', 'dark')); u = e.h / '.config/systemd/user'; assert {p.name for p in u.iterdir()} == {'arclight-break.service', 'arclight-break.timer'}; ok(e.run('mode', 'auto')); ok(e.run('breaks', 'off')); assert {p.name for p in u.iterdir()} == {'arclight-mode.service', 'arclight-mode.timer'}
def test_bad_times_change_nothing(e):
    ok(e.run('apply')); a = e.snap()
    for x in (['7'], ['25:00', '19:00'], ['07:00'], ['07:00', '7:00'], ['07:60', '19:00'], ['07:00', '19:00', '20:00'], ['day', 'night']): r = e.run('mode', 'auto', *x); clean(r); assert r.returncode == 2, x
    same(a, e.snap())
def test_auto_failure_is_reported_and_leaves_nothing(e): ok(e.run('apply')); a = e.snap(); e.stub('systemctl', 'echo "no user manager" >&2; exit 1'); r = e.run('mode', 'auto'); clean(r); assert r.returncode != 0 and 'no user manager' in r.stdout; same(a, e.snap())
def test_auto_with_a_damaged_times_file_is_harmless(e): ok(e.run('apply')); (e.h / '.local/share/arclight/auto').write_text('??'); ok(e.run('_auto')); ok(e.run('status')); ok(e.run('repair')); assert not _light(e)
def test_status_says_when_admin_apps_lack_this_look(e):
    ok(e.run('apply')); ok(e.run('accent', 'fern')); r = e.run('status'); ok(r); there = Path('/usr/share/icons/Arclight-Fern-Apps').exists(); assert ('ok       admin apps' in r.stdout) == there and ('run ./install.sh' in r.stdout) == (not there or not Path('/usr/bin/qt6ct').exists()), r.stdout
def test_backup_from_an_earlier_version_learns_new_settings(e):
    e.dconf('write', FRAME, "'system'"); a = e.snap(); ok(e.run('apply')); b = e.h / '.local/share/arclight/backup.json'; j = json.loads(b.read_text()); t = j['time']; del j['keys'][FRAME]; b.write_text(json.dumps(j))
    ok(e.run('apply')); j = json.loads(b.read_text()); assert j['keys'][FRAME] == "'system'" and j['time'] == t; ok(e.run('mode', 'light')); assert e.dconf('read', FRAME) == "'light'"; ok(e.run('apply')); assert json.loads(b.read_text())['keys'][FRAME] == "'system'"
    ok(e.run('mode', 'dark')); assert e.dconf('read', FRAME) == "'system'"; ok(e.run('mode', 'light')); ok(e.run('undo')); same(a, e.snap())
def test_a_setting_that_keeps_apps_dark_is_explained(e):
    f = e.file('.config/gtk-3.0/settings.ini', '[Settings]\ngtk-application-prefer-dark-theme=1\n'); r = e.run('apply'); ok(r); assert 'stay dark' not in r.stdout; r = e.run('mode', 'light'); ok(r); assert 'stay dark' in r.stdout and str(f) in r.stdout and f.read_text().endswith('=1\n')
def test_apply_twice_then_undo(e): a = e.snap(); ok(e.run('apply')); ok(e.run('apply')); ok(e.run('accent', 'ember')); ok(e.run('undo')); same(a, e.snap())
def test_accent_switches_every_part(e):
    ok(e.run('apply')); ok(e.run('accent', 'ember')); assert e.dconf('read', '/org/cinnamon/theme/name') == "'Arclight-Ember'"
    assert 'Arclight-Ember' in e.dconf('read', '/org/cinnamon/desktop/background/picture-uri'); assert 'Name=Arclight-Ember' in (e.h / '.config/kdeglobals').read_text(); assert '#e0ab66' in (e.h / '.config/gtk-4.0/gtk.css').read_text()
    for i in ('cinnamon', 'gnome'): assert e.dconf('read', f'/org/{i}/desktop/interface/cursor-theme') == "'Arclight-Ember'"
    assert 'Inherits=Arclight-Ember' in (e.h / '.icons/default/index.theme').read_text(); assert (e.h / '.local/share/icons/Arclight-Ember/cursors/arrow').is_symlink()
def test_pointer_is_found_by_the_x_library(e):
    code = "import ctypes as C; x = C.CDLL('libXcursor.so.1'); x.XcursorLibraryLoadImage.restype = C.c_void_p; import sys; print(bool(x.XcursorLibraryLoadImage(b'left_ptr', sys.argv[1].encode(), 24)) and x.XcursorLibraryPath)"
    ok(e.run('apply'))
    for n in ('Arclight', 'Arclight-Ember'): p = e.h / '.icons' / n; assert p.is_symlink() and (p / 'cursors/left_ptr').is_file(), p; r = subprocess.run(['python3', '-c', code, n], env=e.env(), capture_output=True, text=True); assert r.returncode == 0 and r.stdout.strip() != 'False', r.stderr
    ok(e.run('undo')); assert not (e.h / '.icons').exists()
def test_own_folder_with_our_name_is_kept(e): p = e.file('.icons/Arclight/mine', 'x'); r = e.run('apply'); ok(r); assert 'your own' in r.stdout; ok(e.run('undo')); assert p.read_text() == 'x'
def test_pointer_size_reaches_every_app(e):
    def size(): return subprocess.run(['dbus-run-session', '--', 'sh', '-ec', '. "$HOME/.xsessionrc"; printf %s "$XCURSOR_SIZE"'], env=e.env(), capture_output=True, text=True, check=True).stdout
    e.dconf('write', '/org/cinnamon/desktop/interface/cursor-size', '43'); ok(e.run('apply')); assert size() == '43'; e.dconf('write', '/org/cinnamon/desktop/interface/cursor-size', '32'); assert size() == '32'; e.stub('gsettings', 'exit 1'); assert size() == ''
def test_pointer_size_is_published_at_once(e):
    f = e.top / 'xrdb'; e.stub('xrdb', f'cat > {f}'); real = e.env; e.env = lambda: {**real(), 'DISPLAY': ':none'}; e.dconf('write', '/org/cinnamon/desktop/interface/cursor-size', '43'); ok(e.run('apply')); assert f.read_text() == 'Xcursor.size: 43\n'
    f.unlink(); e.stub('xrdb', 'exit 1'); ok(e.run('accent', 'ember')); (e.bin / 'xrdb').unlink(); ok(e.run('undo'))
def app(e, name, icon): e.file(f'.local/share/applications/{name}.desktop', f'[Desktop Entry]\nType=Application\nName={name}\nExec=true\nIcon={icon}\n')
def logo(e, name, size, box, where='.local/share/icons/hicolor/{0}x{0}/apps'):
    from PIL import Image
    im = Image.new('RGBA', (size, size)); im.paste((200, 40, 40, 255), box); p = e.h / where.format(size) / f'{name}.png'; p.parent.mkdir(parents=True, exist_ok=True); im.save(p); return p
def icons(e, name, accent=''): return {p.parent.parent.name: p for p in (e.h / f'.local/share/icons/Arclight{accent}-Apps').glob(f'*/apps/{name}.*')}
def symbol(style, key, name): sys.path.insert(0, str(ROOT)); import appicons; return appicons.tiles(json.loads((ROOT / 'dist/app-icons/symbols.json').read_text()), style, key)[name].encode()
def is_tile(p): from PIL import Image; im = Image.open(p); k = im.width; return im.getpixel((0, 0))[3] == 0 and im.getpixel((k // 2, k // 10 + 1))[3] > 245 and im.getpixel((k // 10 + 1, k // 2))[3] > 245
def test_every_app_gets_a_tile(e):
    app(e, 'one', 'com.example.One'); logo(e, 'com.example.One', 256, (100, 100, 156, 156)); app(e, 'fc', 'org.freecad.FreeCAD'); app(e, 'ff', 'firefox'); app(e, 'path', '/opt/x.png'); app(e, 'gone', 'com.example.Gone'); app(e, 'nm', 'nm-device-wireless')
    app(e, 'bad', 'com.example.Bad'); e.file('.local/share/icons/hicolor/64x64/apps/com.example.Bad.png', 'not a picture'); app(e, 'empty', 'com.example.Empty'); logo(e, 'com.example.Empty', 64, (0, 0, 0, 0)); app(e, 'tiny', 'com.example.Tiny'); logo(e, 'com.example.Tiny', 16, (0, 0, 16, 16)); app(e, 'evil', '../../../x'); (e.h / '.local/share/applications/dead.desktop').symlink_to('/nowhere')
    a = e.snap(); ok(e.run('apply'))
    for n in ('com.example.One', 'org.freecad.FreeCAD', 'firefox', 'com.example.Tiny'): got = icons(e, n); assert len(got) == 7 and is_tile(got['64x64']) and is_tile(got['24x24']), (n, got)
    for n in ('com.example.Gone', 'com.example.Bad', 'com.example.Empty', 'x', 'nm-device-wireless'): assert not icons(e, n), n
    assert (icons(e, 'nemo')['scalable']).read_bytes() == symbol('lit', 'arc', 'files'); assert 'arclight.py" icons' in (e.h / '.config/autostart/arclight-icons.desktop').read_text(); ok(e.run('undo')); same(a, e.snap())
def test_undo_works_without_the_icon_maker(e): a = e.snap(); ok(e.run('apply')); s = e.h / '.local/share/arclight'; (s / 'appicons.py').unlink(); r = e.run('icons', cli=s / 'arclight.py'); refused(r, 'missing'); ok(e.run('undo', cli=s / 'arclight.py')); same(a, e.snap())
def test_icon_styles_switch_and_stay(e):
    app(e, 'one', 'com.example.One'); logo(e, 'com.example.One', 128, (20, 20, 100, 60)); app(e, 'fc', 'org.freecad.FreeCAD'); ok(e.run('apply')); seen = {}
    for s in ('one', 'full', 'lit'): r = e.run('icons', s); ok(r); assert f'"{s}"' in r.stdout; seen[s] = (icons(e, 'com.example.One')['48x48'].read_bytes(), icons(e, 'utilities-terminal')['scalable'].read_bytes())
    assert seen['one'][0] != seen['lit'][0] and len({v[1] for v in seen.values()}) == 3
    ok(e.run('icons', 'one')); ok(e.run('accent', 'ember')); assert (icons(e, 'nemo', '-Ember')['scalable']).read_bytes() == symbol('one', 'ember', 'files'); ok(e.run('apply')); assert '"one"' in e.run('icons').stdout
    for k in ('cinnamon', 'gnome'): assert e.dconf('read', f'/org/{k}/desktop/interface/icon-theme') == "'Arclight-Ember'"
    r = e.run('icons', 'shiny'); clean(r); assert r.returncode == 2; r = e.run('icons', 'lit', 'one'); clean(r); assert r.returncode == 2
def test_plain_icons_are_the_originals(e):
    from PIL import Image
    app(e, 'one', 'com.example.One'); logo(e, 'com.example.One', 256, (100, 100, 156, 156)); app(e, 'fc', 'org.freecad.FreeCAD'); app(e, 'ff', 'firefox'); ok(e.run('apply')); ok(e.run('icons', 'plain'))
    assert Image.open(icons(e, 'com.example.One')['64x64']).getbbox() == (4, 4, 60, 60) and '256x256' not in icons(e, 'com.example.One'); assert not icons(e, 'firefox') and not icons(e, 'nemo')
    assert icons(e, 'org.freecad.FreeCAD')['scalable'].read_bytes() == Path('/usr/share/icons/Papirus/64x64/apps/freecad.svg').read_bytes()
def test_icons_from_every_place_apps_use(e):
    import gzip
    xpm = '/* XPM */\nstatic char *x[] = {\n"32 32 1 1",\n"a c #cc3030",\n' + ',\n'.join(['"' + 'a' * 32 + '"'] * 32) + '\n};\n'; svg = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="40" fill="#c33"/></svg>'
    app(e, 'x', 'oldapp.xpm'); e.file('.local/share/pixmaps/oldapp.xpm', xpm); app(e, 'z', 'zipped'); e.file('.local/share/icons/hicolor/scalable/apps/zipped.svgz', gzip.compress(svg.encode())); app(e, 'l', 'loose'); logo(e, 'loose', 64, (0, 0, 64, 64), '.local/share/icons')
    app(e, 'd', 'dotted'); logo(e, 'dotted', 64, (0, 0, 64, 64), '.icons/hicolor/{0}x{0}/apps'); ok(e.run('apply'))
    for n in ('oldapp', 'zipped', 'loose', 'dotted'): assert is_tile(icons(e, n)['32x32']), n
def test_new_icons_never_hide_papirus(e): _lookup(e, 'Arclight', 'dark')
def test_new_icons_never_hide_papirus_when_light(e): _lookup(e, 'Arclight-Light', 'light')
def _lookup(e, theme, mode):
    app(e, 'one', 'com.example.One'); logo(e, 'com.example.One', 128, (0, 0, 128, 128)); app(e, 's', 'com.example.S-symbolic'); logo(e, 'com.example.S-symbolic', 64, (0, 0, 64, 64)); logo(e, 'edit-copy', 48, (0, 0, 48, 48)); ok(e.run('apply')); ok(e.run('mode', mode))
    code = "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk; t = Gtk.IconTheme(); t.set_search_path(['" + str(e.h) + "/.local/share/icons', '/usr/share/icons']); t.set_custom_theme('" + theme + "'); print(*[t.lookup_icon(n, 48, 0).get_filename() for n in ('edit-copy', 'com.example.One', 'com.example.S-symbolic', 'folder', 'nemo')], sep='\\n')"
    r = subprocess.run(['python3', '-c', code], capture_output=True, text=True); f = r.stdout.split('\n'); assert '/Papirus' in f[0] and ('/Papirus-Dark/' in f[0]) == (mode == 'dark') and f'/{theme}-Apps/' in f[1] and '/hicolor/' in f[2] and f'/{theme}/' in f[3] and f'/{theme}-Apps/' in f[4], r.stdout + r.stderr[-300:]
def test_icons_refresh_only_when_apps_change(e):
    app(e, 'kept', 'com.example.Kept'); logo(e, 'com.example.Kept', 128, (0, 0, 128, 90)); ok(e.run('apply')); d = e.h / '.local/share/icons/Arclight-Apps'; i = d.stat().st_ino; r = e.run('icons'); ok(r); assert 'up to date' in r.stdout and d.stat().st_ino == i
    k = icons(e, 'com.example.Kept')['48x48']; k.write_bytes(k.read_bytes() + b'reused')
    app(e, 'new', 'com.example.New'); logo(e, 'com.example.New', 128, (0, 0, 128, 128)); ok(e.run('icons')); assert is_tile(icons(e, 'com.example.New')['48x48']); assert icons(e, 'com.example.Kept')['48x48'].read_bytes().endswith(b'reused')
    (e.h / '.local/share/applications/new.desktop').unlink(); ok(e.run('icons')); assert not icons(e, 'com.example.New')
def test_installer_makes_icons_after_the_icon_package(e): s = (ROOT / 'install.sh').read_text(); assert s.index('./arclight.py apply') < s.index('system.sh main') < s.index('./arclight.py icons')
def test_login_never_breaks(e):
    """/etc/X11/Xsession runs under "set -e": any failing line in our block would end the login."""
    ok(e.run('apply'))
    def login(): t0 = time.time(); r = subprocess.run(['sh', '-ec', '. "$HOME/.xsessionrc"; echo "in:$XCURSOR_SIZE"'], env=e.env(), capture_output=True, text=True, timeout=20); assert r.returncode == 0 and r.stdout.startswith('in:'), r; assert time.time() - t0 < 5; return r.stdout.strip()
    e.dconf('write', '/org/cinnamon/desktop/interface/cursor-size', '43'); assert login() == 'in:43', 'must also work before the session bus is up'
    for body in ('exit 1', 'exit 127', 'echo "No such schema"', 'echo 0', 'echo "4 3; rm x"', 'sleep 60'): e.stub('gsettings', body); assert login() == 'in:', body
    (e.bin / 'gsettings').unlink(); e.stub('timeout', 'exit 127'); assert login() == 'in:'
def test_old_login_block_is_refreshed(e):
    p = e.file('.xsessionrc', 'export A=1\n# >>> arclight\nexport OLD=1\n# <<< arclight\nexport B=2\n'); ok(e.run('apply')); t = p.read_text(); assert 'OLD' not in t and 'XCURSOR_SIZE' in t and t.count('>>> arclight') == 1 and t.startswith('export A=1\n') and t.endswith('export B=2\n'), t; ok(e.run('undo')); assert p.read_text() == 'export A=1\nexport B=2\n'
def test_pointer_size_is_never_touched(e): K = '/org/cinnamon/desktop/interface/cursor-size'; e.dconf('write', K, '43'); ok(e.run('apply')); assert e.dconf('read', K) == '43'; ok(e.run('undo')); assert e.dconf('read', K) == '43'
def test_installed_copy_works_without_source_folder(e):
    ok(e.run('apply')); inst = e.h / '.local/share/arclight/arclight.py'; ok(e.run('accent', 'ember', cli=inst)); ok(e.run('repair', cli=inst)); ok(e.run('undo', cli=inst))
def test_apply_never_enables_night_light(e): ok(e.run('apply')); assert e.dconf('read', '/org/cinnamon/settings-daemon/plugins/color/night-light-enabled') == ''
# ---- failures must be loud and must not lose the saved look
def test_failed_setting_write_is_reported(e): e.stub('dconf', '[ "$1" = write ] && { echo "write refused" >&2; exit 1; }; exec /usr/bin/dconf "$@"'); r = e.run('apply'); clean(r); assert r.returncode != 0, 'reported success: ' + r.stdout[-300:]
def test_unreadable_settings_abort_before_any_change(e):
    a = e.snap(); e.stub('dconf', '[ "$1" = read ] && { echo "no bus" >&2; exit 1; }; exec /usr/bin/dconf "$@"'); r = e.run('apply'); clean(r); assert r.returncode != 0, r.stdout; e.stub('dconf', 'exec /usr/bin/dconf "$@"')
    assert not (e.h / '.local/share/arclight/backup.json').exists(), 'saved an empty backup'; same(a, e.snap())
def test_failed_undo_keeps_the_backup(e):
    ok(e.run('apply')); e.stub('dconf', 'case $1 in write|reset) exit 1;; esac; exec /usr/bin/dconf "$@"'); r = e.run('undo'); clean(r); assert r.returncode != 0, r.stdout; assert (e.h / '.local/share/arclight/backup.json').exists(), 'backup deleted after a failed undo'
def test_corrupt_backup_is_explained(e): ok(e.run('apply')); (e.h / '.local/share/arclight/backup.json').write_text('{"time": '); refused(e.run('undo'), 'backup'); assert (e.h / '.themes/Arclight').is_dir()
def test_missing_theme_files_stop_early(e):
    alone = e.top / 'alone'; alone.mkdir(); shutil.copy(CLI, alone / 'arclight.py'); a = e.snap(); refused(e.run('apply', cli=alone / 'arclight.py'), 'missing', 'not found'); same(a, e.snap())
def test_killed_midway_can_be_undone(e):
    a = e.snap(); e.stub('gtk-update-icon-cache', 'kill -9 $PPID'); e.run('apply'); assert (e.h / '.local/share/arclight/backup.json').exists(); (e.bin / 'gtk-update-icon-cache').unlink(); ok(e.run('undo')); same(a, e.snap())
def test_status_survives_missing_files(e): ok(e.run('apply')); (e.h / '.local/share/arclight/accent').unlink(); (e.h / '.config/gtk-4.0/gtk.css').unlink(); (e.h / '.config/kdeglobals').unlink(); r = e.run('status'); clean(r); assert 'CHANGED' in r.stdout
def test_status_exit_code_flags_drift(e): ok(e.run('apply')); e.dconf('write', '/org/cinnamon/theme/name', "'Other'"); assert e.run('status').returncode != 0; ok(e.run('repair')); ok(e.run('status'))
def test_breaks_failure_is_reported(e): ok(e.run('apply')); e.stub('systemctl', 'echo "no user manager" >&2; exit 1'); r = e.run('breaks', 'on'); clean(r); assert r.returncode != 0, r.stdout
def test_editor_install_failure_does_not_stop_the_rest(e): e.file('.config/Code/User/settings.json', '{}'); e.stub('code', 'echo boom >&2; exit 1'); r = e.run('apply'); clean(r); assert 'skip' in r.stdout; assert e.dconf('read', '/org/cinnamon/theme/name') == "'Arclight'"
# ---- the user's own files
def _xs(e, text):
    p = e.file('.xsessionrc', text); a = e.snap(); ok(e.run('apply')); r = subprocess.run(['bash', '-c', '. "$HOME/.xsessionrc"; printf %s "$MINE"'], env=e.env(), capture_output=True, text=True); ok(e.run('undo')); same(a, e.snap()); return r.stdout
def test_xsessionrc_without_final_newline(e): v = _xs(e, 'export MINE=one'); assert v == 'one', repr(v)
def test_xsessionrc_normal(e): assert _xs(e, '# hi\nexport MINE=two\n') == 'two'
def test_xsessionrc_blank_file_is_kept(e): _xs(e, '\n')
def test_unrelated_kde_settings_are_kept(e): e.file('.config/kdeglobals', '[KFileDialog Settings]\nShow hidden files=true\n\n[General]\nfixed=Hack,10\nColorScheme=BreezeDark\n'); a = e.snap(); ok(e.run('apply')); t = (e.h / '.config/kdeglobals').read_text(); assert 'Show hidden files=true' in t and 'fixed=Hack,10' in t, 'settings lost'; assert 'ColorScheme=Arclight' in t and 'BreezeDark' not in t; ok(e.run('undo')); same(a, e.snap())
def test_unrelated_file_at_command_path_is_kept(e): p = e.file('.local/bin/arclight', '#!/bin/sh\necho mine\n'); e.run('apply'); assert p.read_text().endswith('mine\n') and not p.is_symlink(); e.run('undo'); assert p.exists()
def test_terminal_profiles_made_later_survive_undo(e):
    ok(e.run('apply')); mine = '11111111-2222-3333-4444-555555555555'; l = e.dconf('read', TERM + 'list'); e.dconf('write', TERM + 'list', l[:-1] + f", '{mine}']"); e.dconf('write', f'{TERM}:{mine}/visible-name', "'Later'"); e.dconf('write', TERM + 'default', f"'{mine}'"); ok(e.run('undo'))
    assert mine in e.dconf('read', TERM + 'list'), 'profile lost'; assert PROFILE not in e.dconf('read', TERM + 'list'); assert mine in e.dconf('read', TERM + 'default')
def test_home_with_spaces_and_quotes(e):
    ok(e.run('apply')); u = e.dconf('read', '/org/cinnamon/desktop/background/picture-uri').strip('\'"'); from urllib.parse import unquote, urlparse; assert Path(unquote(urlparse(u).path)).is_file(), u; ok(e.run('status')); ok(e.run('undo'))
test_home_with_spaces_and_quotes.home = "it's ünï home"
def test_two_applies_at_once(e):
    ps = [subprocess.Popen(['dbus-run-session', '--', 'python3', str(CLI), 'apply'], env=e.env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(3)]; outs = [p.communicate(timeout=50) for p in ps]
    assert not any('Traceback' in o[1] for o in outs), [o[1][-250:] for o in outs]; ok(e.run('status')); assert not list(e.h.rglob('*.arclight-new'))
# ---- things changed while the theme is on
def test_kde_and_qt_settings_saved_later_survive_undo(e):
    e.file('.config/kdeglobals', '[General]\nColorScheme=BreezeDark\nfixed=Hack,10\n'); ok(e.run('apply')); k = e.h / '.config/kdeglobals'; k.write_text(k.read_text() + '\n[KFileDialog Settings]\nSort by=Date\n')
    q = e.h / '.config/qt6ct/qt6ct.conf'; q.write_text(q.read_text() + '\n[SettingsWindow]\ngeometry=abc\n'); ok(e.run('undo')); t = k.read_text()
    assert 'Sort by=Date' in t and 'ColorScheme=BreezeDark' in t and 'fixed=Hack,10' in t, t; assert 'Arclight' not in t and '[Colors' not in t, t; assert 'geometry=abc' in q.read_text() and 'Arclight' not in q.read_text() and 'color_scheme_path' not in q.read_text(), q.read_text()
def test_kde_file_left_blank_is_removed(e): ok(e.run('apply')); ok(e.run('accent', 'ember')); ok(e.run('undo')); assert not (e.h / '.config/kdeglobals').exists() and not (e.h / '.config/qt5ct').exists()
def test_own_wallpaper_is_kept(e):
    ok(e.run('apply')); W = '/org/cinnamon/desktop/background/picture-uri'; e.dconf('write', W, "'file:///home/me/cat.jpg'")
    for a in (['accent', 'ember'], ['repair'], ['apply']): ok(e.run(*a)); assert 'cat.jpg' in e.dconf('read', W), f'{a} replaced the wallpaper'
def test_xsessionrc_lines_added_later_survive_undo(e): ok(e.run('apply')); p = e.h / '.xsessionrc'; p.write_text(p.read_text() + 'export LATER=1\n'); ok(e.run('undo')); assert p.read_text() == 'export LATER=1\n'
def test_editor_theme_chosen_later_survives_undo(e): p = e.file('.config/Code/User/settings.json', '{"workbench.colorTheme": "Old"}'); ok(e.run('apply')); p.write_text('{"workbench.colorTheme": "New", "b": 1}'); ok(e.run('undo')); assert strip_jsonc(p.read_text()) == {'workbench.colorTheme': 'New', 'b': 1}
def test_editor_changes_made_later_survive_undo(e): p = e.file('.config/Code/User/settings.json', '{\n    "workbench.colorTheme": "Old"\n}\n'); ok(e.run('apply')); p.write_text(p.read_text().replace('\n}', ',\n    "b": 1\n}')); ok(e.run('undo')); assert strip_jsonc(p.read_text()) == {'workbench.colorTheme': 'Old', 'b': 1}
def test_breaks_unit_is_valid_and_removed(e):
    ok(e.run('apply')); ok(e.run('breaks', 'on')); u = e.h / '.config/systemd/user'; r = subprocess.run(['systemd-analyze', '--user', 'verify', str(u / 'arclight-break.timer'), str(u / 'arclight-break.service')], env=e.env(), capture_output=True, text=True); assert 'arclight' not in r.stderr, r.stderr; ok(e.run('breaks', 'off')); assert not u.exists()
test_breaks_unit_is_valid_and_removed.home = "ho%me it's"
# ---- comfort and breaks
N = '/org/cinnamon/settings-daemon/plugins/color/'
def test_comfort_on_off_and_undo(e):
    e.dconf('write', N + 'night-light-temperature', 'uint32 3500'); a = e.snap(); ok(e.run('apply')); ok(e.run('comfort', 'on')); assert e.dconf('read', N + 'night-light-enabled') == 'true' and e.dconf('read', N + 'night-light-temperature') == 'uint32 5000'
    ok(e.run('comfort', 'off')); assert e.dconf('read', N + 'night-light-enabled') == 'false'; ok(e.run('undo')); same(a, e.snap())
def _popup(e, window='0x1', state='', saver='The screensaver is inactive', notify='exit 0'):
    log = e.top / 'said'; log.unlink(missing_ok=True); e.stub('xprop', f'case "$*" in *-root*) echo "_NET_ACTIVE_WINDOW(WINDOW): window id # {window}";; *) echo "{state}";; esac'); e.stub('cinnamon-screensaver-command', f'echo "{saver}"'); e.stub('notify-send', f'echo "$*" >> {log}; {notify}'); r = e.run('_break'); return r, log.read_text() if log.exists() else ''
def test_break_popup_shows_only_when_it_should(e):
    ok(e.run('apply')); r, s = _popup(e); ok(r); assert 'Rest your eyes' in s; r, s = _popup(e, state='_NET_WM_STATE(ATOM) = _NET_WM_STATE_FULLSCREEN'); ok(r); assert not s, 'shown over a full-screen window'
    r, s = _popup(e, saver='The screensaver is active'); ok(r); assert not s, 'shown on a locked screen'; r, s = _popup(e, notify='exit 1'); clean(r); assert r.returncode != 0
def test_undo_stops_the_break_timer(e): ok(e.run('apply')); ok(e.run('breaks', 'on')); e.stub('systemctl', f'echo "$*" >> {e.top}/sc'); ok(e.run('undo')); assert 'disable --now arclight-break.timer' in (e.top / 'sc').read_text(); assert not (e.h / '.config/systemd').exists()
def test_status_before_apply(e): r = e.run('status'); clean(r); assert r.returncode != 0 and 'not applied' in r.stdout
# ---- rarer states
def test_second_command_waits_for_the_first(e):
    import fcntl; ok(e.run('apply'))
    l = os.open(e.h, os.O_RDONLY)
    if l:
        fcntl.flock(l, fcntl.LOCK_EX); p = subprocess.Popen(['dbus-run-session', '--', 'python3', str(CLI), 'accent', 'ember'], env=e.env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True); time.sleep(2); assert p.poll() is None, 'did not wait'; assert (e.h / '.local/share/arclight/accent').read_text() == 'arc'; os.close(l)
    assert p.wait(30) == 0; assert (e.h / '.local/share/arclight/accent').read_text() == 'ember'
def test_real_gtk4_assets_folder_comes_back(e): e.file('.config/gtk-4.0/assets/a.svg', '<svg/>'); (e.h / '.config/gtk-4.0/gtk-dark.css').symlink_to('/x/d.css'); a = e.snap(); ok(e.run('apply')); assert not (e.h / '.config/gtk-4.0/gtk-dark.css').is_symlink(); ok(e.run('undo')); same(a, e.snap())
def test_undo_works_when_our_own_files_are_gone(e): e.file('.config/kdeglobals', '[General]\nfixed=Hack\n'); a = e.snap(); ok(e.run('apply')); shutil.rmtree(e.h / '.local/share/arclight/config'); ok(e.run('undo')); same(a, e.snap())
def test_broken_editor_file_is_left_alone(e): p = e.file('.config/Code/User/settings.json', '{"a": "never closed'); r = e.run('apply'); ok(r); assert 'left alone' in r.stdout; assert p.read_text() == '{"a": "never closed'; ok(e.run('undo')); assert p.read_text() == '{"a": "never closed'
def test_editor_theme_added_then_file_edited(e):
    for k, s in enumerate(('{\n    "a": 1\n}\n', '{}', '{\n    // note\n}\n')): p = e.file('.config/Code/User/settings.json', s); ok(e.run('apply')); p.write_text(p.read_text().rstrip().rstrip('}').rstrip() + (',' if '"a"' in s or s == '{}' else '') + '\n    "z": 2\n}\n') if k < 2 else None; ok(e.run('undo')); v = strip_jsonc(p.read_text()); assert 'workbench.colorTheme' not in v and (k == 2 or v['z'] == 2), v
def test_missing_dconf_is_explained(e): e.stub('dconf', 'exit 127'); r = e.run('apply'); clean(r); assert r.returncode != 0 and 'settings' in r.stderr
def test_unwritable_home_is_explained(e): (e.h / '.config').chmod(0o500); r = e.run('apply'); (e.h / '.config').chmod(0o700); clean(r); assert r.returncode != 0 and 'enied' in r.stderr, r.stderr
# ---- upgrading from the first release (the version that made your real backup)
OLD = ROOT / 'tests/fixtures/arclight-first-release.py'
def test_upgrade_from_first_release(e):
    old = e.top / 'old'; old.mkdir(); shutil.copy(OLD, old / 'arclight.py'); (old / 'dist').symlink_to(ROOT / 'dist'); s = '{\n    "a": 1,\n    "workbench.colorTheme": "GitHub Dark Default"\n}\n'
    e.file('.config/Code/User/settings.json', s); (e.h / '.config/gtk-4.0').mkdir(); (e.h / '.config/gtk-4.0/gtk.css').symlink_to('/x/gtk.css'); e.file('.icons/default/index.theme', '[icon theme]\nInherits=Mine\n'); e.dconf('write', '/org/cinnamon/theme/name', "'Osaka'"); a = e.snap()
    ok(e.run('apply', cli=old / 'arclight.py')); ok(e.run('apply')); r = e.run('status'); ok(r); ok(e.run('undo')); b = e.snap(); d, keys = diff(a, b); assert not keys and all(v == ('-', 'dir') for v in d.values()), d
# ---- editor settings: must parse afterwards, must come back byte for byte
SETTINGS = {'normal': '{\n    "a": 1,\n    "workbench.colorTheme": "Mine",\n    "b": 2\n}\n', 'last_key': '{\n    "a": 1,\n    "workbench.colorTheme": "Mine"\n}', 'no_key': '{\n    "a": 1\n}\n', 'empty_object': '{}', 'empty_file': '', 'blank_file': '\n',
    'commented_key': '{\n    // "workbench.colorTheme": "Off",\n    "a": 1\n}\n', 'brace_in_comment': '// my {settings}\n{\n    "a": "// not a comment"\n}\n', 'block_comment': '/* { "workbench.colorTheme": "Off" } */\n{"workbench.colorTheme":"Mine"}', 'unicode': '{\n    "é": "日本語 🎉",\n    "workbench.colorTheme": "Mïne"\n}\n', 'crlf': '{\r\n    "a": 1\r\n}\r\n', 'comment_only_object': '{\n    // nothing yet\n}\n', 'comments_inside_the_setting': '{"workbench.colorTheme" /* : "X" */ : // y\n "Mine" /* z */, "a": 1}', 'nested': '{\n  "[x]": {"workbench.colorTheme": "Inner"},\n  "a": 1\n}\n'}
def _settings(text):
    def t(e):
        p = e.file('.config/Code/User/settings.json', text); a = e.snap(); r = e.run('apply'); clean(r); v = strip_jsonc(p.read_text()); assert v.get('workbench.colorTheme') == 'Arclight', p.read_text(); ok(e.run('accent', 'ember')); assert strip_jsonc(p.read_text())['workbench.colorTheme'] == 'Arclight Ember'; ok(e.run('undo')); same(a, e.snap())
    return t
for _n, _t in SETTINGS.items(): globals()['test_settings_' + _n] = _settings(_t)
def test_settings_symlink_stays_a_link(e): real = e.file('dot/settings.json', '{"a": 1}'); (e.h / '.config/Code/User').mkdir(parents=True); (e.h / '.config/Code/User/settings.json').symlink_to(real); a = e.snap(); ok(e.run('apply')); assert (e.h / '.config/Code/User/settings.json').is_symlink(); ok(e.run('undo')); same(a, e.snap())
def test_settings_not_utf8_left_alone(e): p = e.file('.config/Code/User/settings.json', b'{"a": "\xff\xfe"}'); r = e.run('apply'); clean(r); assert p.read_bytes() == b'{"a": "\xff\xfe"}'; assert e.dconf('read', '/org/cinnamon/theme/name') == "'Arclight'"; ok(e.run('undo'))
# ---- arguments
def test_bad_arguments_fail(e):
    for a in (['nope'], ['accent'], ['accent', 'red'], ['comfort', 'maybe'], ['apply', 'extra']): r = e.run(*a); clean(r); assert r.returncode != 0, a
def test_help_succeeds(e): r = e.run('--help'); ok(r); assert 'undo' in r.stdout
def test_commands_before_apply_explain_themselves(e):
    for a in (['undo'], ['repair'], ['accent', 'ember'], ['comfort', 'on'], ['breaks', 'on']): refused(e.run(*a), 'not been applied', 'apply')
def test_refuses_root(e):
    r = subprocess.run(['bwrap', '--dev-bind', '/', '/', '--unshare-user', '--uid', '0', '--gid', '0', 'python3', str(CLI), 'apply'], env=e.env(), capture_output=True, text=True); refused(r, 'sudo')

def one(n):
    f = globals()[n]; e = Env(getattr(f, 'home', 'home')); t = time.time()
    try: f(e); return n, None, time.time() - t
    except Exception as x: return n, f'{type(x).__name__}: {str(x)[:420]}', time.time() - t
    finally: e.close()
if __name__ == '__main__':
    names = [n for n in globals() if n.startswith('test_') and (not sys.argv[1:] or any(a in n for a in sys.argv[1:]))]; t = time.time()
    with cf.ThreadPoolExecutor(6) as p: res = list(p.map(one, names))
    for n, err, s in res: print(f"{'FAIL' if err else 'pass'}  {n[5:]}" + (f'\n        {err}' if err else ''))
    bad = sum(bool(r[1]) for r in res); print(f'{len(res)} tests, {len(res) - bad} passed, {bad} failed, {time.time() - t:.0f} s'); sys.exit(bool(bad))
