#!/usr/bin/env python3
"""Tests of system.sh and install.sh. system.sh runs as fake root (bwrap) on throwaway copies of the system folders; the real ones are read-only.
   Boot image, GRUB config and apt are stubs that record what they were asked. Run: python3 tests/test_system.py [name ...]"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SYS = Path(os.environ.get('ARC_SYS', ROOT / 'system.sh')); INS = Path(os.environ.get('ARC_INS', ROOT / 'install.sh'))
BIND = {'themes': '/usr/share/themes', 'icons': '/usr/share/icons', 'backgrounds': '/usr/share/backgrounds', 'plymouth': '/usr/share/plymouth', 'lightdm': '/etc/lightdm',
        'default': '/etc/default', 'alternatives': '/etc/alternatives', 'boot': '/boot/grub', 'grubd': '/etc/grub.d', 'varlib': '/var/lib', 'log': '/var/log'}
GREETER = '[Greeter]\nbackground=/usr/share/backgrounds/mine.jpg\ntheme-name=Mint-X\nclock-format=%H:%M:%S\n'

class Box:
    def __init__(self):
        w = self.w = Path(tempfile.mkdtemp(prefix='arcsys-'))
        for d in ('themes', 'icons', 'backgrounds', 'boot/themes', 'varlib/dpkg/info', 'varlib/dpkg/updates', 'log', 'bin', 'lightdm'): (w / d).mkdir(parents=True)
        for a, b in (('/usr/share/plymouth', 'plymouth'), ('/etc/default', 'default'), ('/etc/grub.d', 'grubd'), ('/etc/alternatives', 'alternatives'), ('/var/lib/dpkg/alternatives', 'varlib/dpkg/alternatives')):
            shutil.copytree(a, w / b, symlinks=True, ignore_dangling_symlinks=True, dirs_exist_ok=True)
        shutil.copy('/var/lib/dpkg/status', w / 'varlib/dpkg/status')
        (w / 'default/grub.d/99_arclight.cfg').unlink(missing_ok=True); (w / 'grubd/06_arclight').unlink(missing_ok=True); shutil.rmtree(w / 'plymouth/themes/arclight', ignore_errors=True)   # start from a system without Arclight
        self.conf = w / 'lightdm/slick-greeter.conf'; self.conf.write_text(GREETER)
        for c in ('update-grub', 'update-initramfs', 'apt-get'): self.stub(c)
        self.proj = w / 'proj'; self.proj.mkdir(); shutil.copy(SYS, self.proj / 'system.sh'); shutil.copy(INS, self.proj / 'install.sh'); (self.proj / 'dist').symlink_to(ROOT / 'dist')
        self.run(cmd=['update-alternatives', '--remove', 'default.plymouth', '/usr/share/plymouth/themes/arclight/arclight.plymouth'])
    def stub(self, n, body='exit 0'): p = self.w / 'bin' / n; p.write_text(f'#!/bin/bash\necho "{n} $*" >> /var/log/calls\n{body}\n'); p.chmod(0o755)
    def calls(self): p = self.w / 'log/calls'; return p.read_text() if p.exists() else ''
    def run(self, *a, cmd=None):
        inner = cmd or ['./system.sh', *a]
        cmd = ['bwrap', '--ro-bind', '/', '/', '--dev', '/dev', '--proc', '/proc', '--tmpfs', '/tmp']
        for k, v in BIND.items(): cmd += ['--bind', str(self.w / k), v]
        cmd += ['--ro-bind', str(self.w / 'bin'), '/opt', '--bind', str(self.proj), '/mnt', '--ro-bind', str(ROOT), str(ROOT), '--unshare-user', '--uid', '0', '--gid', '0', '--setenv', 'PATH', '/opt:/usr/sbin:/usr/bin:/sbin:/bin', '--chdir', '/mnt', *inner]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=50)
    def snap(self):
        o = {}
        for k in BIND:
            if k in ('log',): continue
            for p in (self.w / k).rglob('*'): r = str(p.relative_to(self.w)); o[r] = 'link ' + os.readlink(p) if p.is_symlink() else 'dir' if p.is_dir() else p.read_bytes()
        return o
    def close(self): shutil.rmtree(self.w, ignore_errors=True)
def ok(r): assert r.returncode == 0, (r.stdout + r.stderr)[-500:]
def bad(r): assert r.returncode != 0, 'exit code 0: ' + r.stdout[-250:]; assert 'Traceback' not in r.stderr, r.stderr[-300:]
def same(a, b): d = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k) and not k.endswith('alternatives.log')); assert not d, d[:6]
def conf(b): return dict(l.split('=', 1) for l in b.conf.read_text().splitlines() if '=' in l)

def _old_boot(b):
    """What earlier versions of Arclight left in the boot folders."""
    (b.w / 'default/grub.d/99_arclight.cfg').write_text('GRUB_TIMEOUT=-1\n'); (b.w / 'grubd/06_arclight').write_text('#!/bin/sh\n'); s = b.w / 'plymouth/themes/arclight'; s.mkdir(); (s / 'arclight.plymouth').write_text('x'); g = b.w / 'boot/themes/arclight'; g.mkdir(); (g / 'theme.txt').write_text('x')
    f = '/usr/share/plymouth/themes/arclight/arclight.plymouth'; ok(b.run(cmd=['update-alternatives', '--install', '/usr/share/plymouth/themes/default.plymouth', 'default.plymouth', f, '10'])); ok(b.run(cmd=['update-alternatives', '--set', 'default.plymouth', f])); assert 'arclight' in os.readlink(b.w / 'alternatives/default.plymouth')
def test_full_cycle_restores_everything(b):
    a = b.snap(); ok(b.run('main')); ok(b.run('main')); c = conf(b); assert c['theme-name'] == 'Arclight' and c['clock-format'] == '%H:%M:%S'; assert 'update-' not in b.calls(), b.calls(); ok(b.run('undo')); same(a, b.snap())
def test_remove_boot_brings_the_earlier_one_back(b):
    ok(b.run('main')); (b.w / 'boot/themes/mine').mkdir(); a = b.snap(); _old_boot(b); r = b.run('main'); ok(r); assert 'remove-boot' in r.stdout; ok(b.run('remove-boot')); same(a, b.snap()); assert 'mint-logo' in os.readlink(b.w / 'alternatives/default.plymouth'); c = b.calls(); assert c.count('update-grub') == 1 and c.count('update-initramfs') == 1, c
    ok(b.run('remove-boot')); same(a, b.snap()); assert b.calls() == c
def test_undo_removes_an_old_boot_theme_too(b): a = b.snap(); ok(b.run('main')); _old_boot(b); ok(b.run('undo')); same(a, b.snap())
def test_remove_boot_can_be_repeated_after_a_failure(b): a = b.snap(); _old_boot(b); b.stub('update-grub', 'exit 1'); bad(b.run('remove-boot')); b.stub('update-grub'); b.stub('update-initramfs', 'exit 1'); bad(b.run('remove-boot')); b.stub('update-initramfs'); ok(b.run('remove-boot')); same(a, b.snap())
def test_undo_without_install(b): a = b.snap(); ok(b.run('undo')); same(a, b.snap())
def test_no_greeter_file(b): b.conf.unlink(); a = b.snap(); ok(b.run('main')); assert conf(b)['theme-name'] == 'Arclight'; ok(b.run('undo')); same(a, b.snap())
def test_greeter_file_without_header(b): b.conf.write_text('theme-name=Mint-X\n'); a = b.snap(); ok(b.run('main')); assert conf(b)['theme-name'] == 'Arclight'; ok(b.run('undo')); same(a, b.snap())
def test_greeter_file_with_duplicates_and_comments(b): b.conf.write_text('# mine\n[Greeter]\ntheme-name=A\ntheme-name=B\nx=é\n'); a = b.snap(); ok(b.run('main')); assert conf(b)['theme-name'] == 'Arclight'; ok(b.run('undo')); same(a, b.snap())
def test_login_settings_changed_later_survive_undo(b): ok(b.run('main')); b.conf.write_text(b.conf.read_text().rstrip('\n') + '\nactivate-numlock=true\n'); ok(b.run('undo')); c = conf(b); assert c.get('activate-numlock') == 'true', c; assert c['theme-name'] == 'Mint-X' and 'icon-theme-name' not in c
def test_missing_theme_files_change_nothing(b):
    (b.proj / 'dist').unlink(); a = b.snap(); bad(b.run('main')); same(a, b.snap())
def test_unknown_words_are_refused(b): bad(b.run('nope')); bad(b.run()); bad(b.run('boot'))
def _missing(b, *pk): p = b.w / 'varlib/dpkg/status'; p.write_text('\n\n'.join(s for s in p.read_text().split('\n\n') if s.split('\n')[0] not in ['Package: ' + k for k in pk]))
def test_missing_packages_are_installed(b): _missing(b, 'papirus-icon-theme', 'qt6ct'); ok(b.run('main')); c = b.calls(); assert 'papirus-icon-theme' in c, 'icons need Papirus, never installed: ' + c; assert 'qt6ct' in c and 'qt5ct' not in c, c
def test_offline_package_install_is_reported(b): _missing(b, 'qt5ct'); b.stub('apt-get', 'exit 100'); r = b.run('main'); bad(r); assert 'qt5ct' in r.stdout + r.stderr; assert conf(b)['theme-name'] == 'Arclight'
def test_files_are_readable_by_the_login_screen(b):
    ok(b.run('main')); n = [p for d in ('themes', 'icons', 'backgrounds') for p in (b.w / d).rglob('*') if not p.stat().st_mode & 4 or p.is_dir() and not p.stat().st_mode & 1]; assert not n, n[:3]; assert b.conf.stat().st_mode & 0o777 == 0o644
def test_planted_python_module_is_not_run_as_root(b): (b.proj / 'configparser.py').write_text('raise SystemExit("PLANTED")'); r = b.run('main'); assert 'PLANTED' not in r.stderr; ok(r)

def _install(b, *a, cli='exit 0', sy='exit 0', sudo='exec "$@"'):
    log = b.w / 'steps'; log.write_text('')
    for n, body in (('arclight.py', cli), ('system.sh', sy)): p = b.proj / n; p.unlink(missing_ok=True); p.write_text(f'#!/bin/bash\necho "{n} $*" >> {log}\n{body}\n'); p.chmod(0o755)
    p = b.w / 'bin/sudo'; p.write_text('#!/bin/bash\n' + sudo + '\n'); p.chmod(0o755); r = subprocess.run([str(b.proj / 'install.sh'), *a], env=dict(PATH=f"{b.w / 'bin'}:/usr/bin:/bin", HOME=str(b.w)), capture_output=True, text=True, timeout=20); return r, log.read_text().split('\n')[:-1]
def test_install_order(b): r, s = _install(b); ok(r); assert s == ['arclight.py apply', 'system.sh main', 'arclight.py icons'], s
def test_install_options(b):
    r, s = _install(b, '--no-boot'); ok(r); assert s == ['arclight.py apply', 'system.sh main', 'arclight.py icons'], s; r, s = _install(b, '--user'); ok(r); assert s == ['arclight.py apply'], s
    for a in (['--nope'], ['--user', 'extra']): r, s = _install(b, *a); bad(r); assert s == [], s
def test_install_stops_if_desktop_part_fails(b): r, s = _install(b, cli='exit 1'); bad(r); assert s == ['arclight.py apply'], s; assert 'All installed' not in r.stdout
def test_install_reports_partial_failure(b): r, s = _install(b, sy='[ $1 = main ] && exit 1; exit 0'); bad(r); assert 'All installed' not in r.stdout; assert 'arclight.py icons' in s, s
def test_uninstall_restores_desktop_even_if_sudo_is_refused(b): (b.w / '.local/share/arclight').mkdir(parents=True); (b.w / '.local/share/arclight/backup.json').touch(); r, s = _install(b, '--uninstall', sudo='exit 1'); bad(r); assert 'arclight.py undo' in s, s
def test_uninstall_can_be_repeated_after_a_refused_password(b):
    (b.w / '.local/share/arclight').mkdir(parents=True); m = b.w / '.local/share/arclight/backup.json'; m.write_text('{}'); undo = f'[ $1 = undo ] && {{ [ -e {m} ] || exit 1; rm {m}; }}; exit 0'
    r, s = _install(b, '--uninstall', cli=undo, sudo='exit 1'); bad(r); r, s = _install(b, '--uninstall', cli=undo); ok(r); assert 'system.sh undo' in s, s

def one(n):
    t = time.time(); b = Box()
    try: globals()[n](b); return n, None
    except Exception as x: return n, f'{type(x).__name__}: {str(x)[:400]}'
    finally: b.close()
if __name__ == '__main__':
    names = [n for n in globals() if n.startswith('test_') and (not sys.argv[1:] or any(a in n for a in sys.argv[1:]))]; t = time.time()
    with cf.ThreadPoolExecutor(4) as p: res = list(p.map(one, names))
    for n, e in res: print(f"{'FAIL' if e else 'pass'}  {n[5:]}" + (f'\n        {e}' if e else ''))
    k = sum(bool(e) for _, e in res); print(f'{len(res)} tests, {len(res) - k} passed, {k} failed, {time.time() - t:.0f} s'); sys.exit(bool(k))
