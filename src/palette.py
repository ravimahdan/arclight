"""Arclight design tokens. Every surface (GTK, Cinnamon, Qt, terminal, editor, login) reads these."""
import colorsys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = Path(os.environ.get('ARC_DIST', ROOT / 'dist'))      # build_all.py points this at a temporary folder

# Grey level in the Mint-Y-Dark source -> Arclight slate. Blue-tinted, never pure black or pure white:
# pure white on pure black causes halation, the main cause of dark-theme eye strain.
RAMP = [(0x00, '#000000'), (0x08, '#070b10'), (0x18, '#0d141b'), (0x20, '#101922'), (0x23, '#131c25'),
        (0x2f, '#18222c'), (0x35, '#1d2935'), (0x3c, '#243240'), (0x46, '#2c3c4b'), (0x50, '#354757'),
        (0x60, '#46596a'), (0x6d, '#566a7b'), (0x7f, '#6c8091'), (0x90, '#8395a5'), (0xa8, '#9cadbb'),
        (0xc3, '#b9c7d2'), (0xda, '#d0dbe4'), (0xe1, '#d6e0e8'), (0xff, '#e4ecf2')]

# The same for the light looks, from the greys in Mint-Y. Paper with a little blue in it instead of pure white, which glares.
RAMP_LIGHT = [(0x00, '#0a1218'), (0x21, '#1a2731'), (0x30, '#24323e'), (0x40, '#31414e'), (0x66, '#4a5c6b'), (0x78, '#566878'),
              (0x90, '#5f7180'), (0x9d, '#6a7b89'), (0xa8, '#748592'), (0xb1, '#97a6b2'), (0xbd, '#b3c1cb'), (0xc9, '#c2cfd8'),
              (0xdb, '#d3dde4'), (0xeb, '#e2e9ee'), (0xf0, '#e7edf1'), (0xf8, '#edf2f5'), (0xfc, '#f2f6f8'), (0xff, '#f6f9fb')]

# bright = strongest text, on_fill = text on an accent area, glass = panel, idle = frame of windows in the background, term = terminal
SURFACE = dict(edge='#0d141b', header='#131c25', window='#18222c', view='#1d2935', raised='#243240', hover='#2c3c4b', line='#354757',
               muted='#8395a5', soft='#b9c7d2', text='#d0dbe4', bright='#e4ecf2', on_fill='#e4ecf2', on_fill_soft='#b9c7d2',
               glass='#0d141b', idle='#243240', term='#131c25', card='rgba(228, 236, 242, 0.055)', shadow='rgba(0, 0, 0, 0.45)',
               numbers='#5d7183', comment='#7f92a3', param='#c9b9a4', prop='#5cc4d8')
LIGHT = dict(edge='#cdd8e0', header='#e2e9ee', window='#edf2f5', view='#f6f9fb', raised='#fafcfd', hover='#dbe4ea', line='#c2cfd8',
             muted='#566878', soft='#3c4d5b', text='#24323e', bright='#1a2731', on_fill='#f4f9fb', on_fill_soft='#d5e4ea',
             glass='#e6edf1', idle='#c2cfd8', term='#f6f9fb', card='#fafcfd', shadow='rgba(26, 39, 49, 0.24)',
             numbers='#768794', comment='#5a6c7b', param='#74592f', prop='#0f6b80')

STATUS = dict(red='#e8736c', orange='#e0a05a', yellow='#dcc06c', green='#7fc08a', purple='#b59ae0', blue='#7fb2ea')
STATUS_LIGHT = dict(red='#b34139', orange='#96581a', yellow='#7d6412', green='#2c7542', purple='#7853b9', blue='#2d67b4')
AREA = dict(red='#8f3b38', green='#2f6b42', orange='#7a5620')                   # coloured buttons and bars that carry text
AREA_LIGHT = dict(red='#a8423d', green='#2f7547', orange='#8a5a1c')

# 16 terminal colours: normal then bright. All readable on the terminal's own background.
ANSI = ['#243240', '#e8736c', '#7fc08a', '#dcb86c', '#7fb2ea', '#b59ae0', '#5cc4d8', '#c4d0da',
        '#6c8091', '#f28f88', '#9bd4a4', '#ebcf8d', '#9fc6f2', '#cab5ec', '#84d7e6', '#e4ecf2']
ANSI_LIGHT = ['#24323e', '#b34139', '#2c7542', '#7d6412', '#2d67b4', '#7853b9', '#107185', '#566878',
              '#748592', '#9c2f28', '#1f6034', '#665009', '#1f5398', '#633fa3', '#0b5b6c', '#1a2731']

# (lines, icons, focus and links; areas that carry text), first on dark, then on light. spark = the accent of the one contrasting arc in the wallpaper.
ACCENTS = {
    'arc':    dict(dark=('#5cc4d8', '#176579'), light=('#0f6b80', '#1a7587'), spark='ember'),       # cyan
    'ember':  dict(dark=('#e0ab66', '#7a4f1c'), light=('#885716', '#92601f'), spark='arc'),         # amber
    'fern':   dict(dark=('#69c287', '#28683d'), light=('#256f3e', '#2e7947'), spark='ember'),       # green
    'iris':   dict(dark=('#bb9cf1', '#6a4ba0'), light=('#734aba', '#7b58b8'), spark='arc'),         # violet
    'rose':   dict(dark=('#ea90b4', '#933f61'), light=('#aa3664', '#b4416f'), spark='arc'),         # pink
    'cobalt': dict(dark=('#84acf1', '#345b9d'), light=('#2b5fb7', '#3769c1'), spark='ember'),       # blue
}


def _looks():
    out = {}
    for accent, a in ACCENTS.items():
        base = 'Arclight' if accent == 'arc' else f'Arclight-{accent.title()}'
        for mode in ('dark', 'light'):
            pale = mode == 'light'; name = base + '-Light' * pale; bright, fill = a[mode]
            out[name] = dict(name=name, title=name.replace('-', ' '), key=accent + '-light' * pale, accent=accent, light=pale, bright=bright, fill=fill,
                             lamp=a['dark'][0], spark=ACCENTS[a['spark']][mode][0], s=LIGHT if pale else SURFACE, st=STATUS_LIGHT if pale else STATUS,
                             area=AREA_LIGHT if pale else AREA, ansi=ANSI_LIGHT if pale else ANSI, dark=base)
    return out

LOOKS = _looks()                                          # theme name -> everything needed to draw it


def rgb(h):
    h = h.lstrip('#')
    if len(h) in (3, 4): h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def hexs(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in c)
def mix(a, b, t):
    a, b = rgb(a), rgb(b); return hexs(x + (y - x) * t for x, y in zip(a, b))
def rgba(h, a): return 'rgba(%d, %d, %d, %s)' % (*rgb(h), a)
def hls(c): return colorsys.rgb_to_hls(*(v / 255 for v in c))
def unhls(h, l, s): return tuple(v * 255 for v in colorsys.hls_to_rgb(h, min(1, max(0, l)), min(1, max(0, s))))

def lum(h):
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (f(v / 255) for v in rgb(h)); return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)

def ramp(v, light=False):
    r = RAMP_LIGHT if light else RAMP
    for (a, ca), (b, cb) in zip(r, r[1:]):
        if v <= b: return rgb(mix(ca, cb, (v - a) / (b - a)))
    return rgb(r[-1][1])

SRC_L = hls(rgb('#1f9ede'))[1]

def recolor(c, look, fill):
    """Map one source colour to a look. `fill` = colour paints an area rather than text or a line."""
    r, g, b = c; h, l, s = hls(c); deg = h * 360; own = look['s']; light = look['light']
    if max(c) - min(c) < 16: return ramp(.3 * r + .59 * g + .11 * b, light)
    if 190 <= deg <= 225:
        if s < .35: return rgb(mix(own['window'], look['bright'], .20))      # tinted hover
        base = look['fill' if fill else 'bright']; th, tl, ts = hls(rgb(base))
        if l > .70: return rgb(mix(base if not fill else look['bright'], own['view' if light else 'bright'], min(.9, (l - .5) * 1.7)))
        return unhls(th, tl + (l - SRC_L) * .8, ts)
    tgt = 'red' if deg < 14 or deg > 330 else 'orange' if deg < 42 else 'yellow' if deg < 65 else 'green' if deg < 170 else 'purple'
    th, tl, ts = hls(rgb(look['st'][tgt]))
    if fill and not light: tl, ts = tl - (.27 if tgt == 'red' else .24), ts * (.58 if tgt == 'red' else .72)
    return unhls(th, tl + (l - .58) * .6, ts)


def report():
    rows = []
    for name, a in LOOKS.items():
        s = a['s']
        rows += [(name, 'text / view', s['text'], s['view'], 7, 14), (name, 'text / window', s['text'], s['window'], 7, 14), (name, 'text / panel', s['text'], s['glass'], 7, 14),
                 (name, 'muted / window', s['muted'], s['window'], 4.5, 14), (name, 'selected text / fill', s['on_fill'], a['fill'], 4.5, 14),
                 (name, 'accent / window', a['bright'], s['window'], 4.5, 14), (name, 'accent / view', a['bright'], s['view'], 4.5, 14), (name, 'accent / header', a['bright'], s['header'], 4.5, 14),
                 (name, 'strong / hover tint', s['bright'], mix(s['window'], a['bright'], .18), 7, 15)]
    for name in ('Arclight', 'Arclight-Light'):
        a = LOOKS[name]; s = a['s']
        rows += [(name, k, v, s['view'], 4.5, 14) for k, v in a['st'].items()] + [(name, f'text / {k} area', s['on_fill'], v, 4.5, 14) for k, v in a['area'].items()]
        rows += [(name, k, s[k], s['window'], 3 if k == 'numbers' else 4.5, 14) for k in ('comment', 'param', 'prop', 'numbers')]
        rows += [(name, f'ansi {i}', v, s['term'], 3.5 if i == 8 else 4.5, 15) for i, v in enumerate(a['ansi']) if i]
    bad = 0
    for n, w, f, b, lo, hi in rows:
        c = contrast(f, b); ok = lo <= c <= hi; bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {n:22} {w:22} {f} on {b}  {c:5.2f}  (target {lo}-{hi})")
    return bad

if __name__ == '__main__': raise SystemExit(report())
