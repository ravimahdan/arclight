#!/usr/bin/env python3
"""Build the Arclight GTK / Cinnamon / window themes from the installed Mint-Y-Dark-Aqua and Mint-Y-Aqua (GPL-3+)."""
import os, re, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from palette import *

SRC, SRC_LIGHT, METACITY = Path('/usr/share/themes/Mint-Y-Dark-Aqua'), Path('/usr/share/themes/Mint-Y-Aqua'), Path('/usr/share/themes/Mint-Y/metacity-1')
COLOR = re.compile(r'#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*(?:,\s*[\d.]+\s*)?\)')
DECL = re.compile(r'(@define-color\s+[\w-]+\s+|[\w-]+\s*:\s*)([^;{}]*)(?=[;}])')

def tokens(a):
    s = a['s']
    return dict(bright=a['bright'], fill=a['fill'], mid=mix(a['fill'], a['bright'], .5), on_fill=s['on_fill'], strong=s['bright'], text=s['text'],
                knob=s['on_fill'] if a['light'] else a['bright'], term=s['term'], shadow=s['shadow'], pane=lambda x: rgba(s['glass'], x),
                muted=s['muted'], line=s['line'], header=s['header'], window=s['window'], view=s['view'],
                scroll=mix(s['line'], s['muted'], .35), hair=rgba(a['bright'], .28), focus=rgba(a['bright'], .65),
                line_soft=rgba(s['muted'], .16), tint=rgba(a['bright'], .16), tint_solid=mix(s['window'], a['bright'], .18), glass=rgba(s['header'], .97))

def named(a):
    """Semantic colours libadwaita apps read, in both the @define-color and --variable spellings."""
    s, S, B, on = a['s'], a['st'], a['area'], a['s']['on_fill']
    return {'accent_bg_color': a['fill'], 'accent_fg_color': on, 'accent_color': a['bright'],
        'destructive_bg_color': B['red'], 'destructive_fg_color': on, 'destructive_color': S['red'],
        'success_bg_color': B['green'], 'success_fg_color': on, 'success_color': S['green'],
        'warning_bg_color': B['orange'], 'warning_fg_color': on, 'warning_color': S['orange'],
        'error_bg_color': B['red'], 'error_fg_color': on, 'error_color': S['red'],
        'window_bg_color': s['window'], 'window_fg_color': s['text'], 'view_bg_color': s['view'], 'view_fg_color': s['text'],
        'headerbar_bg_color': s['header'], 'headerbar_fg_color': s['text'], 'headerbar_border_color': s['text'],
        'headerbar_backdrop_color': s['window'], 'sidebar_bg_color': s['header'], 'sidebar_fg_color': s['text'],
        'sidebar_backdrop_color': s['window'], 'secondary_sidebar_bg_color': s['window'], 'secondary_sidebar_fg_color': s['text'],
        'secondary_sidebar_backdrop_color': s['window'], 'card_bg_color': s['card'], 'card_fg_color': s['text'],
        'dialog_bg_color': s['window'], 'dialog_fg_color': s['text'], 'popover_bg_color': s['raised'], 'popover_fg_color': s['text'],
        'thumbnail_bg_color': s['raised'], 'thumbnail_fg_color': s['text'], 'overview_bg_color': s['header'], 'overview_fg_color': s['text']}

def one(tok, accent, fill):
    if tok[0] == '#':
        out = hexs(recolor(rgb(tok[:7]), accent, fill)); return out + (tok[7:] if len(tok) == 9 else '')
    n = re.findall(r'[\d.]+', tok); c = tuple(int(v) for v in n[:3])
    return rgba(hexs(recolor(c, accent, fill)), n[3]) if len(n) > 3 else hexs(recolor(c, accent, fill))

def css(text, accent):
    def decl(m):
        p = m.group(1); name = p.split()[1] if p.startswith('@') else p.rstrip(': \n').strip()
        fill = 'bg' in name if p.startswith('@') else 'background' in name
        return p + COLOR.sub(lambda c: one(c.group(0), accent, fill), m.group(2))
    # Mint paints "suggested" buttons green in GTK 3; make them the accent, as libadwaita does.
    def suggested(m):
        if 'suggested-action' not in m.group(1): return m.group(0)
        def sh(c):
            h, l, s = hls(rgb(c.group(0)))
            return hexs(unhls(200 / 360, l + .02, .75)) if .2 < h < .45 and s > .2 else c.group(0)
        return m.group(1) + '{' + re.sub(r'#[0-9a-fA-F]{6}\b', sh, m.group(2)) + '}'
    text = re.sub(r'([^{}]+)\{([^{}]*)\}', suggested, text)
    text = DECL.sub(decl, text)
    for k, v in named(accent).items():
        text = re.sub(r'(@define-color %s )[^;]+' % k, lambda m: m.group(1) + v, text)
        text = re.sub(r'(--%s:\s*)[^;}]+' % k.replace('_', '-'), lambda m: m.group(1) + v, text)
    return text

def overlay(name, accent):
    t = (ROOT / 'overlay' / name).read_text()
    k = tokens(accent)                                    # {{pane 0.90}} = the panel's colour, that solid
    return re.sub(r'\{\{(\w+)(?: ([\d.]+))?\}\}', lambda m: k[m.group(1)](m.group(2)) if m.group(2) else k[m.group(1)], t)

def image(p, accent):
    im = Image.open(p); im = im.convert('RGBA'); px = np.array(im)
    flat = px[..., :3].reshape(-1, 3); uniq, inv = np.unique(flat, axis=0, return_inverse=True)
    out = np.array([recolor(tuple(int(v) for v in c), accent, True) for c in uniq])
    px[..., :3] = np.clip(np.rint(out[inv.reshape(-1)]), 0, 255).astype('uint8').reshape(px.shape[0], px.shape[1], 3)
    Image.fromarray(px).save(p, optimize=True)

def previews(a):
    s = a['s']; box = lambda w, h, body: (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>', w, h)
    r = lambda x, y, w, h, f, rx=0, line='none': f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" rx="{rx}" stroke="{line}"/>'
    dots = lambda x, y, cols: ''.join(f'<circle cx="{x + 13 * i}" cy="{y}" r="4" fill="{c}"/>' for i, c in enumerate(cols))
    panel = r(0, 0, 247, 60, s['window']) + r(8.5, 6.5, 90, 34, s['header'], 5, s['line']) + r(14, 12, 78, 10, a['fill'], 3) + r(14, 27, 52, 5, s['muted'], 2) + \
        r(0, 44, 247, 16, s['glass']) + r(0, 44, 247, 1, a['bright']) + dots(12, 53, [a['bright'], s['muted'], s['muted']]) + r(205, 50, 34, 5, s['soft'], 2)
    gtk = r(0, 0, 120, 35, s['window']) + r(8, 8, 46, 19, a['fill'], 5) + r(18, 16, 26, 3, s['on_fill'], 1) + r(64, 11, 28, 13, a['bright'], 6.5) + f'<circle cx="85.500" cy="17.5" r="5" fill="{s["header"]}"/>' + dots(106, 17.5, [a['bright']])
    win = r(0, 0, 100, 32, s['window']) + r(0, 0, 100, 20, s['header']) + r(0, 20, 100, 1, a['bright']) + r(28, 8, 34, 4, s['text'], 2) + dots(74, 10, [s['muted'], s['muted']])
    return {'cinnamon': box(247, 60, panel), 'gtk-3.0': box(120, 35, gtk), 'metacity-1': box(100, 32, win)}

def split(text, accent):
    """In a light look, the parts for apps that insist on being dark keep the dark colours of the same accent."""
    mark, out = '@media (prefers-color-scheme: dark)', ''
    while accent['light'] and mark in text:
        i = text.index(mark); j = text.index('{', i) + 1; depth = 1
        while depth: depth += {'{': 1, '}': -1}.get(text[j], 0); j += 1
        out, text = out + css(text[:i], accent) + css(text[i:j], LOOKS[accent['dark']]), text[j:]
    return out + css(text, accent)

def finish(css_text, ov, accent):
    s = accent['s']; t = css_text + overlay(ov, accent)
    # lit edge on the focused window, quiet edge on the rest
    t = re.sub(r'(@define-color wm_border )[^;]+', r'\g<1>' + mix(s['window'], accent['bright'], .38), t)
    t = re.sub(r'(@define-color wm_border_unfocused )[^;]+', r'\g<1>' + s['idle'], t)
    return re.sub(r'(@define-color wm_highlight )[^;]+', r'\g<1>' + s['raised'], t)

def build(name, accent):
    out = DIST / 'themes' / name
    if out.exists(): shutil.rmtree(out)
    shutil.copytree(SRC_LIGHT if accent['light'] else SRC, out); shutil.copytree(METACITY, out / 'metacity-1', dirs_exist_ok=True); night = LOOKS[accent['dark']]
    for junk in list(out.rglob('thumbnail.png')) + [out / 'openbox-3', out / 'xfwm4']:   # Mint's own previews and unused window managers
        shutil.rmtree(junk) if junk.is_dir() else junk.unlink(missing_ok=True)
    for p in out.rglob('*'):
        if p.is_dir() or 'metacity-1' in p.parts: continue
        look = night if 'dark' in p.stem else accent      # e.g. gtk-dark.css, for apps that insist on being dark
        if p.suffix == '.png': image(p, look)
        elif p.suffix in ('.css', '.rc') or p.name == 'gtkrc':
            t = p.read_text()
            p.write_text(split(t, look) if p.suffix == '.css' else COLOR.sub(lambda c: one(c.group(0), look, True), t))
        elif p.suffix == '.svg': p.write_text(COLOR.sub(lambda c: one(c.group(0), look, True), p.read_text()))
    for d, ov in (('gtk-3.0', 'gtk3.css'), ('gtk-4.0', 'gtk4.css')):
        f, g = out / d / 'gtk.css', out / d / 'gtk-dark.css'; f.write_text(finish(f.read_text(), ov, accent))
        g.write_text(finish(g.read_text(), ov, night) if accent['light'] else f.read_text())
    for f in (*out.glob('lib*/base.css'), *out.glob('lib*/base-hc.css'), *out.glob('libadwaita-1.9/gtk.css')):
        f.write_text(f.read_text() + overlay('adw.css', accent))
    f = out / 'cinnamon/cinnamon.css'; f.write_text(f.read_text() + overlay('cinnamon.css', accent))
    (out / 'index.theme').write_text(f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={name}
Comment={'Calm paper and arc light. Derived from Mint-Y' if accent['light'] else 'Calm slate and arc light. Derived from Mint-Y-Dark'} by Linux Mint, GPL-3+
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={name}
MetacityTheme={name}
IconTheme={name}
CursorTheme={name}
ButtonLayout=:minimize,maximize,close
""")
    for part, (svg, w, h) in previews(accent).items():     # what System Settings > Themes shows
        subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h), '-o', str(out / part / 'thumbnail.png')], input=svg.encode(), check=True)
    shutil.copy('/usr/share/doc/mint-themes/copyright', out / 'COPYRIGHT.mint-themes')
    # Named colours for sandboxed (Flatpak) libadwaita apps, which can't see Mint's patched loader.
    c = DIST / 'config/gtk-4.0'; c.mkdir(parents=True, exist_ok=True)
    (c / f'{name}.css').write_text('/* Arclight: colours only, so app layouts can never break. */\n' +
        ''.join(f'@define-color {k} {v};\n' for k, v in named(accent).items()))

if __name__ == '__main__':
    if report(): sys.exit('contrast check failed')
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: list(pool.map(build, LOOKS, LOOKS.values()))
    print('built', *LOOKS)
