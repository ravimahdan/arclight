#!/usr/bin/env python3
"""Arclight's shipped icons: folders and app symbols, all drawn from src/glyphs.py. Everything else comes from the Papirus package on the user's computer."""
import json, shutil, sys
from pathlib import Path
from palette import *
from glyphs import *
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import appicons

def folder(items, accent, small):
    """A folder in the accent colour with a dark symbol on its front."""
    h, l, s = hls(rgb(accent)); up = 0
    while lum(hexs(unhls(h, .52 + up, s * .62))) < .28: up += .01      # violet and blue look darker than they measure, so lift them to match the others
    front, back, lip, ink = (hexs(unhls(h, v, k)) for v, k in ((.52 + up, s * .62), (.38 + up, s * .60), (.62 + up, s * .66), (.17, s * .55)))
    size = 1.42 if small else 1.12; at = 32 - 12 * size
    mark = f'<g transform="translate({at:.2f} {at + 5:.2f}) scale({size})">{shapes(items, ink, 2.5 if small else 2.1, .3)}</g>' if items else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<path d="M4 15a5 5 0 0 1 5-5h14.5a5 5 0 0 1 3.6 1.5L31.5 16H55a5 5 0 0 1 5 5v25H4z" fill="{back}"/>'
            f'<rect x="4" y="21" width="56" height="34" rx="5" fill="{front}"/><path d="M4.3 24.5A5 5 0 0 1 9 21h46a5 5 0 0 1 4.7 3.5A5 5 0 0 0 55 22.3H9a5 5 0 0 0-4.7 2.2z" fill="{lip}"/>{mark}</svg>\n')

pack = DIST / 'app-icons'
if pack.exists(): shutil.rmtree(pack)
pack.mkdir(parents=True)
symbols = {'colours': {k: [v, HUES_LIGHT[k]] for k, v in HUES.items()}, 'drawings': {g: [GLYPHS[g][0], shapes(GLYPHS[g][1], 'COLOUR')] for g in NAMES}, 'names': {n: g for g, ns in NAMES.items() for n in ns}}
(pack / 'symbols.json').write_text(json.dumps(symbols, indent=0, sort_keys=True) + '\n')
for name, look in LOOKS.items():
    out = DIST / 'icons' / name
    if out.exists(): shutil.rmtree(out)
    dirs = [('16x16', 16, 'Type=Scalable\nMinSize=8\nMaxSize=27\n', True), ('scalable', 64, 'Type=Scalable\nMinSize=28\nMaxSize=512\n', False)]; n = 0
    for sub, _, _, small in dirs:
        d = out / sub / 'places'; d.mkdir(parents=True)
        for g, names in FOLDERS.items():
            (d / f'{names[0]}.svg').write_text(folder(GLYPHS[g][1] if g else None, look['lamp'], small)); n += len(names)
            for x in names[1:]: (d / f'{x}.svg').symlink_to(f'{names[0]}.svg')
    apps = f'{name}-Apps'; others = 'Papirus-Light,Mint-Y,breeze' if look['light'] else 'Papirus-Dark,Mint-Y,breeze-dark'
    ix = f'[Icon Theme]\nName={name}\nComment=Arclight folders, app symbols and pointer; other icons from Papirus\nInherits={apps},{others},Adwaita,hicolor\nExample=folder\n\nDirectories=' + ','.join(f'{d[0]}/places' for d in dirs) + '\n'
    for sub, size, kind, _ in dirs: ix += f'\n[{sub}/places]\nContext=Places\nSize={size}\n{kind}'
    (out / 'index.theme').write_text(ix)
    # the app symbols on their own, for login, admin apps and other accounts; each account's own set takes its place once "apply" has run
    out = DIST / 'icons' / apps
    if out.exists(): shutil.rmtree(out)
    tiles = appicons.tiles(symbols, 'lit', look['key'])
    for s in (*(f'{s}x{s}' for s in appicons.SIZES), 'scalable'): (out / s / 'apps').mkdir(parents=True)
    for g, names in NAMES.items():
        (out / 'scalable/apps' / f'{names[0]}.svg').write_text(tiles[g])
        for x in names[1:]: (out / 'scalable/apps' / f'{x}.svg').symlink_to(f'{names[0]}.svg')
    (out / 'index.theme').write_text(appicons.index(apps)); print(name, n, 'folder icons,', len(NAMES), 'app symbols')
