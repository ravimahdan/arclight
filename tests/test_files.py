#!/usr/bin/env python3
"""Checks every built file, and that the build itself fails safely. Run: python3 tests/test_files.py [name ...]"""
import ast, builtins, configparser, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / 'dist'; sys.path.insert(0, str(ROOT / 'src'))
import palette
from palette import LOOKS
TH = [D / 'themes' / n for n in LOOKS]
from PIL import Image

def test_contrast(): assert palette.report() == 0
def test_gtk3_css_parses():
    import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk
    for t in TH:
        for n in ('gtk', 'gtk-dark'): e = []; c = Gtk.CssProvider(); c.connect('parsing-error', lambda *a: e.append(a[2].message)); c.load_from_path(str(t / f'gtk-3.0/{n}.css')); assert not e, e[:3]
def _gtk4_errors(root, globs):
    code = "import gi,sys; gi.require_version('Gtk','4.0'); from gi.repository import Gtk\nn=[0]\nfor f in sys.argv[1:]:\n c=Gtk.CssProvider(); c.connect('parsing-error',lambda p,s,e:n.__setitem__(0,n[0]+1)); c.load_from_path(f)\nprint(n[0])"
    fs = [str(f) for g in globs for f in sorted(Path(root).glob(g))]; assert fs, (root, globs); return int(subprocess.run([sys.executable, '-c', code, *fs], capture_output=True, text=True, check=True).stdout)
def test_gtk4_css_in_use_here_parses():
    """GTK 4.14 loads gtk-4.0 and libadwaita-1.5: no errors allowed."""
    for t in TH: assert _gtk4_errors(t, ['gtk-4.0/*.css', 'libadwaita-1.5/*.css']) == 0
    assert _gtk4_errors(D / 'config/gtk-4.0', ['*.css']) == 0
def test_css_for_newer_libadwaita_is_no_worse_than_mints():
    """The 1.7 and 1.9 folders use syntax this GTK can't read, in Mint's own files too, so they can only be compared here."""
    for t in TH:
        for v in ('1.7', '1.9'): assert _gtk4_errors(t, [f'libadwaita-{v}/*.css']) <= _gtk4_errors('/usr/share/themes/Mint-Y-' + ('Aqua' if LOOKS[t.name]['light'] else 'Dark-Aqua'), [f'libadwaita-{v}/*.css']), v
def test_no_leftover_template_marks(): b = [str(f) for t in TH for f in t.rglob('*.css') if '{{' in f.read_text()]; assert not b, b
def test_pictures_named_in_css_exist():
    known = {'assets/thumbnail-frame.png'}          # also missing in Mint's own theme
    for t in TH: b = {(str(f.relative_to(t)), u) for f in t.rglob('*.css') for u in re.findall(r'url\(["\']?([^"\')]+)', f.read_text()) if not u.startswith(('resource', 'data')) and u not in known and not (f.parent / u).exists()}; assert not b, list(b)[:3]
def test_all_images_open():
    n = 0
    for f in [*D.rglob('*.png'), *D.rglob('*.jpg')]: Image.open(f).load(); n += 1
    assert n > 100, n
def test_all_svgs_are_valid_xml(): fs = [str(f) for f in D.rglob('*.svg')]; assert len(fs) > 100; r = subprocess.run(['xmllint', '--noout', *fs], capture_output=True, text=True); assert r.returncode == 0, r.stderr[:300]
def test_window_frames_are_mints_unchanged():
    """Mint's frames read their colours from the GTK theme, so the files themselves must stay byte for byte the same."""
    for t in TH:
        for f in Path('/usr/share/themes/Mint-Y/metacity-1').iterdir():
            if f.name != 'thumbnail.png': assert (t / 'metacity-1' / f.name).read_bytes() == f.read_bytes(), f.name
def test_previews_for_the_theme_picker():
    for t in TH:
        for part, size in (('cinnamon', (247, 60)), ('gtk-3.0', (120, 35)), ('metacity-1', (100, 32))): assert Image.open(t / part / 'thumbnail.png').size == size
def test_no_mint_blue_left(): b = [f'{f}: {m}' for t in TH for f in t.rglob('*.css') for m in re.findall(r'#1f9ede|#35a854', f.read_text(), re.I)]; assert not b, b[:3]
def test_icon_theme_index_matches_folders():
    for n in LOOKS:
        c = configparser.RawConfigParser(strict=True); c.read(D / 'icons' / n / 'index.theme'); ds = c['Icon Theme']['Directories'].split(','); assert ds
        for d in ds: assert d in c and any((D / 'icons' / n / d).iterdir()), d
        for i in ('folder', 'user-home', 'folder-documents', 'folder-download'): assert (D / 'icons' / n / 'scalable/places' / f'{i}.svg').is_file(), i
def test_every_shipped_icon_is_our_own_drawing():
    """No company logos and nobody else's icons: each picture must be exactly what src/glyphs.py draws, and there may be no others."""
    sys.path.insert(0, str(ROOT / 'src')); import glyphs; pack = D / 'app-icons'; assert [f.name for f in pack.iterdir()] == ['symbols.json']; j = json.loads((pack / 'symbols.json').read_text())
    assert j['drawings'] == {g: [glyphs.GLYPHS[g][0], glyphs.shapes(glyphs.GLYPHS[g][1], 'COLOUR')] for g in glyphs.NAMES} and set(j['names'].values()) == set(glyphs.NAMES)
    for n in LOOKS:
        for d, first in ((D / 'icons' / n / 'scalable/places', {v[0] for v in glyphs.FOLDERS.values()}), (D / 'icons' / f'{n}-Apps/scalable/apps', {v[0] for v in glyphs.NAMES.values()})):
            assert {f.stem for f in d.iterdir() if not f.is_symlink()} == first; assert all(f.exists() for f in d.iterdir())
        assert {f.parent.name for f in (D / 'icons' / n).rglob('*.svg')} == {'places'}
        assert not [f for f in (D / 'icons' / f'{n}-Apps').rglob('*') if f.is_file() and f.suffix not in ('.svg', '.theme')]
def test_credits_name_every_source(): t = (ROOT / 'CREDITS.md').read_text(); assert all(x in t for x in ('Mint-Y', 'Bibata', 'Clement Lefebvre', 'GPL')); assert not subprocess.run(['grep', '-rniIlE', 'jarvis|iron man|marvel', str(ROOT), '--exclude-dir=.git', '--exclude=test_files.py'], capture_output=True, text=True).stdout
def test_pointers_are_complete_and_only_recoloured():
    """Same names, sizes, hot spots and timing as Mint's Bibata, read back by the library every X program uses."""
    import ctypes as C, cursors as K
    class Img(C.Structure): _fields_ = [(n, C.c_uint32) for n in ('version', 'size', 'width', 'height', 'xhot', 'yhot', 'delay')] + [('pixels', C.POINTER(C.c_uint32))]
    class Imgs(C.Structure): _fields_ = [('n', C.c_int), ('images', C.POINTER(C.POINTER(Img))), ('name', C.c_char_p)]
    x = C.CDLL('libXcursor.so.1'); x.XcursorFilenameLoadImages.restype = C.POINTER(Imgs)
    for n, a in LOOKS.items():
        d = D / 'icons' / n / 'cursors'
        if a['light']: assert d.is_symlink() and d.resolve() == (D / 'icons' / a['dark'] / 'cursors').resolve(); continue
        assert {p.name for p in d.iterdir()} == {p.name for p in K.SRC.iterdir()}
        for p in d.iterdir():
            assert p.exists() and (not p.is_symlink() or '/' not in os.readlink(p)), p
            if p.is_symlink(): continue
            a = [h for s, h, _ in K.images(p.read_bytes())]; b = [h for s, h, _ in K.images((K.SRC / p.name).read_bytes()) if s in K.SIZES]; assert a == b and a, p
            for size in (24, 43, 96): i = x.XcursorFilenameLoadImages(str(p).encode(), size); assert i and i.contents.images[0].contents.size == {24: 24, 43: 40, 96: 96}[size], (p, size)
def test_pointer_is_visible_on_every_surface():
    """Body or edge must stand out from windows, folders of the same accent, and white pages."""
    for look in LOOKS.values():
        a = LOOKS[look['dark']]; fill = palette.mix(palette.SURFACE['bright'], a['bright'], .16)
        for bg in ('#ffffff', '#000000', '#808080', look['s']['window'], look['s']['text'], a['bright'], look['bright'], look['fill']): assert max(palette.contrast(fill, bg), palette.contrast(a['fill'], bg)) >= 1.8, (bg, a)
def test_editor_package():
    z = zipfile.ZipFile(D / 'config/vscode/arclight.vsix'); assert z.testzip() is None; pk = json.loads(z.read('extension/package.json'))
    for t in pk['contributes']['themes']: j = json.loads(z.read('extension/' + t['path'][2:])); assert all(re.fullmatch(r'#([0-9a-f]{6}|[0-9a-f]{8})', v) for v in j['colors'].values()); assert j['name'] == t['label']
def test_every_part_knows_the_same_looks():
    """The accents are written down in four places, because the command and the icon maker have to work without the build files."""
    sys.path.insert(0, str(ROOT)); import appicons, arclight; k = {a['key']: a for a in LOOKS.values()}; assert len(k) == 12
    assert arclight.NAMES == {x: a['name'] for x, a in k.items()} and arclight.ACCENT_RGB == {x: a['bright'] for x, a in k.items()}
    pk = json.load(open(D / 'config/vscode/extension/package.json')); assert [t['label'] for t in pk['contributes']['themes']] == list(arclight.EDITOR_NAMES.values())
    assert all(appicons.look_of(x) == (a['bright'], a['light']) for x, a in k.items()) and set(appicons.ACCENTS) == set(palette.ACCENTS)
    line = next(l for l in (ROOT / 'system.sh').read_text().splitlines() if l.startswith('LOOKS=')); assert set(subprocess.run(['bash', '-c', line + '; echo "${LOOKS[@]}"'], capture_output=True, text=True).stdout.split()) == set(LOOKS)
    for d in ('themes', 'icons'): assert {p.name.removesuffix('-Apps') for p in (D / d).iterdir()} == set(LOOKS)
    r = (ROOT / 'README.md').read_text(); assert all(f'`arclight accent {x}`' in r for x in palette.ACCENTS)
def test_light_looks_are_light_and_dark_ones_dark():
    """The main surfaces, read back from the built files; and apps that insist on being dark must still get the dark look of the same accent."""
    for n, a in LOOKS.items():
        t = D / 'themes' / n; css = (t / 'gtk-3.0/gtk.css').read_text(); c = lambda k, s=css: re.search(r'@define-color %s (#\w{6});' % k, s).group(1); bright = [palette.lum(c(k)) > .7 for k in ('theme_bg_color', 'theme_base_color', 'wm_bg')]
        assert bright == [a['light']] * 3, (n, bright); assert (t / 'gtk-3.0/gtk-dark.css').read_text() == (D / 'themes' / a['dark'] / 'gtk-3.0/gtk.css').read_text(), n
        for f in (D / f'config/gtk-4.0/{n}.css', t / 'libadwaita-1.5/base.css'): assert not re.search(r'@define-color window_bg_color #', f.read_text()) or (palette.lum(c('window_bg_color', f.read_text())) > .7) == a['light'], f
        im = Image.open(D / f'backgrounds/{n}.jpg').convert('L').resize((64, 36)); m = sum(im.tobytes()) / 2304; assert (m > 190) if a['light'] else (m < 60), (n, m)
def test_terminal_colours():
    j = json.load(open(D / 'config/terminal.json'))
    for v in j.values(): assert len(v['palette']) == 16 and all(re.fullmatch('#[0-9a-f]{6}', c) for c in v['palette'])
def test_qt_palettes_have_21_colours():
    for f in (D / 'config/qtct').glob('*.conf'):
        for l in f.read_text().splitlines()[1:]: assert len(l.split('=')[1].split(', ')) == 21, l[:40]
def test_no_boot_parts_left():
    """The boot menu and splash were taken out: nothing may build, ship or install them, only remove them."""
    assert not (D / 'grub').exists() and not (D / 'plymouth').exists(); s = (ROOT / 'system.sh').read_text(); assert '--install' not in s and 'GRUB_TIMEOUT' not in s; assert 'system.sh boot' not in (ROOT / 'install.sh').read_text()
def test_no_private_paths_shipped(): h = str(Path.home()).encode(); b = [str(f) for f in D.rglob('*') if f.is_file() and h in f.read_bytes()]; assert not b, b[:3]
def test_no_odd_permissions(): b = [str(f) for f in D.rglob('*') if f.stat().st_mode & 0o7002]; assert not b, b[:3]
def test_shell_scripts_parse():
    for f in [*ROOT.glob('*.sh'), *(ROOT / 'tests').glob('*.sh')]: r = subprocess.run(['bash', '-n', str(f)], capture_output=True, text=True); assert r.returncode == 0, r.stderr
def test_python_names_are_defined_and_used():
    """A small stand-in for a linter: undefined global names and unused imports."""
    import glyphs; star = {k for m in (palette, glyphs) for k in vars(m) if not k.startswith('_')}
    for f in [ROOT / 'arclight.py', ROOT / 'appicons.py', *(ROOT / 'src').glob('*.py')]:
        t = ast.parse(f.read_text()); d = set(dir(builtins)) | {'__file__'}; imp = set(); used = set()
        for n in ast.walk(t):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names: x = (a.asname or a.name).split('.')[0]; d |= star if x == '*' else {x}; imp |= set() if x == '*' else {x}
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)): d.add(n.name)
            elif isinstance(n, ast.arg): d.add(n.arg)
            elif isinstance(n, ast.ExceptHandler) and n.name: d.add(n.name)
            elif isinstance(n, ast.Name): (used if isinstance(n.ctx, ast.Load) else d).add(n.id)
        assert not used - d, (f.name, used - d); assert f.name == 'palette.py' or not imp - used, (f.name, 'unused import', imp - used)
def _copy(): w = Path(tempfile.mkdtemp(prefix='arcb-')); shutil.copytree(ROOT / 'src', w / 'src'); shutil.copytree(ROOT / 'overlay', w / 'overlay'); shutil.copy(ROOT / 'appicons.py', w); return w
def test_failed_build_keeps_the_last_good_one():
    w = _copy(); (w / 'dist').mkdir(); (w / 'dist/keep').write_text('good'); (w / 'overlay/gtk3.css').write_text('a { color: {{nope}}; }'); r = subprocess.run([sys.executable, str(w / 'src/build_all.py')], capture_output=True, text=True)
    try: assert r.returncode != 0 and 'nope' in r.stderr, r.stderr[-200:]; assert (w / 'dist/keep').read_text() == 'good' and not (w / 'dist.new').exists()
    finally: shutil.rmtree(w)
def test_clean_build_is_identical():
    w = _copy(); r = subprocess.run([sys.executable, str(w / 'src/build_all.py')], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]
    h = lambda d: {str(p.relative_to(d)): hashlib.md5(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()}
    try: a, b = h(w / 'dist'), h(D); assert a == b, [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)][:5]
    finally: shutil.rmtree(w)
if __name__ == '__main__':
    bad = k = 0; out = sys.stdout
    for n, f in list(globals().items()):
        if not n.startswith('test_') or sys.argv[1:] and not any(a in n for a in sys.argv[1:]): continue
        k += 1; sys.stdout = open(os.devnull, 'w')
        try: f(); e = None
        except Exception as x: e = f'{type(x).__name__}: {str(x)[:350]}'; bad += 1
        sys.stdout = out; print(f"{'FAIL' if e else 'pass'}  {n[5:]}" + (f'\n        {e}' if e else ''))
    print(f'{k} tests, {k - bad} passed, {bad} failed'); sys.exit(bool(bad))
