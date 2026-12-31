#!/usr/bin/env python3
"""Rebuild everything in dist/. Checks its tools first and only replaces dist/ once every step has worked."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST, NEW, OLD = (HERE.parent / d for d in ('dist', 'dist.new', 'dist.old'))
NEEDS = {'/usr/share/themes/Mint-Y-Dark-Aqua/cinnamon/cinnamon.css': 'mint-themes', '/usr/share/themes/Mint-Y-Aqua/cinnamon/cinnamon.css': 'mint-themes',
         '/usr/share/icons/Bibata-Modern-Ice/cursors/left_ptr': 'mint-cursor-themes',
         '/usr/share/fonts/opentype/inter/Inter-Medium.otf': 'fonts-inter', '/usr/bin/rsvg-convert': 'librsvg2-bin', '/usr/lib/python3/dist-packages/numpy': 'python3-numpy', '/usr/lib/python3/dist-packages/PIL': 'python3-pil'}


def main():
    missing = sorted({pkg for path, pkg in NEEDS.items() if not Path(path).exists()})
    if missing:
        sys.exit('Install these first: sudo apt install ' + ' '.join(missing))
    if OLD.exists() and not DIST.exists():
        OLD.rename(DIST)                                  # an earlier build was stopped in the middle of the swap
    shutil.rmtree(NEW, ignore_errors=True)
    env = {**os.environ, 'ARC_DIST': str(NEW)}
    for group in (('build', 'icons', 'wallpaper'), ('configs', 'cursors')):      # these two add to what the first three made
        jobs = {s: subprocess.Popen([sys.executable, str(HERE / f'{s}.py')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for s in group}
        logs = {s: j.communicate()[0] for s, j in jobs.items()}
        broken = [s for s, j in jobs.items() if j.returncode]
        if broken:
            shutil.rmtree(NEW, ignore_errors=True)
            sys.exit(''.join(f'--- {s}.py\n{logs[s][-600:]}\n' for s in broken) + 'Build stopped. dist/ is unchanged.')
        print('  ok  ' + ', '.join(group))
    shutil.rmtree(OLD, ignore_errors=True)
    if DIST.exists():
        DIST.rename(OLD)
    NEW.rename(DIST)
    shutil.rmtree(OLD, ignore_errors=True)
    print('Built dist/. Apply it with ./install.sh')


if __name__ == '__main__':
    main()
