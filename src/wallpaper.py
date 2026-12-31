#!/usr/bin/env python3
"""Arclight wallpaper: one quiet instrument dial over deep slate. Drawn from the palette; dithered so gradients never band."""
import io, math, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from palette import *

W, H = 3840, 2160
CX, CY = 1390, 1210          # left of centre: desklets, clock and desktop icons on the right stay clear

def arc(r, a0, a1, col, w, op, cap='butt'):
    p = lambda a: (CX + r * math.cos(math.radians(a - 90)), CY + r * math.sin(math.radians(a - 90)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f'<path d="M{x0:.1f} {y0:.1f}A{r} {r} 0 {int((a1-a0)%360>180)} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="{cap}"/>'

def ticks(r0, r1, n, col, w, op, skip=lambda i: False):
    d = ''
    for i in range(n):
        if skip(i): continue
        a = 2 * math.pi * i / n
        d += f'M{CX+r0*math.cos(a):.1f} {CY+r0*math.sin(a):.1f}L{CX+r1*math.cos(a):.1f} {CY+r1*math.sin(a):.1f}'
    return f'<path d="{d}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" fill="none"/>'

def svg(acc, warm, layer):
    g = []
    ring = lambda r, w, op, c=acc: g.append(f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{op}"/>')
    if layer == 'glow':       # the lit parts only; blurred and added underneath
        g += [arc(330, 0, 360 - .01, acc, 16, .9), arc(610, 292, 418, acc, 12, .8), arc(860, 128, 176, acc, 8, .6), arc(610, 214, 232, warm, 12, .7)]
    else:
        ring(330, 5, .85); ring(300, 1.5, .35); ring(372, 1.5, .28)
        g.append(ticks(384, 420, 60, acc, 2.5, .34)); g.append(ticks(384, 440, 12, acc, 4, .55))
        for k in range(10): g.append(arc(232, k * 36 + 5, k * 36 + 31, acc, 30, .15))
        ring(168, 2, .40); ring(150, 1.2, .2)
        ring(610, 1.5, .20); g.append(arc(610, 292, 418, acc, 6, .75, 'round')); g.append(arc(610, 214, 232, warm, 6, .85, 'round'))
        g.append(ticks(630, 648, 180, acc, 2, .20, lambda i: i % 45 > 33))
        ring(860, 1.3, .13); g.append(arc(860, 128, 176, acc, 4, .45, 'round')); g.append(arc(860, 300, 312, acc, 4, .35, 'round'))
        g.append(ticks(880, 892, 240, acc, 1.6, .13, lambda i: i % 60 < 18))
        ring(1180, 1.2, .08); ring(1560, 1.2, .055); ring(2010, 1.2, .04)
        g.append(arc(1180, 62, 96, acc, 3, .20, 'round'))
        for a in (38, 158, 278):
            x, y = CX + 1180 * math.cos(math.radians(a)), CY + 1180 * math.sin(math.radians(a))
            g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{acc}" fill-opacity=".4"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(g)}</svg>'

def raster(s):
    b = subprocess.run(['rsvg-convert', '-w', str(W), '-h', str(H)], input=s.encode(), capture_output=True, check=True).stdout
    im = np.asarray(Image.open(io.BytesIO(b)).convert('RGBA'), dtype=np.float32) / 255
    return im[..., :3] * im[..., 3:], im[..., 3:]

def blur(a, r):              # big soft blur, done small then scaled up
    from PIL import ImageFilter
    k = 8; lo = Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8')).resize((W // k, H // k), Image.BOX).filter(ImageFilter.GaussianBlur(r / k))
    return np.asarray(lo.resize((W, H), Image.BICUBIC), dtype=np.float32) / 255

def make(name, accent):
    acc, warm, light = accent['bright'], accent['spark'], accent['light']
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); f = lambda h: np.array(rgb(h), np.float32) / 255
    low, high = ('#d9e3e9', '#eef3f6') if light else ('#0c1319', '#16222d')
    base = f(low) + (f(high) - f(low)) * (1 - y / H)[..., None] * .8
    tint = lambda h: f(h) - f(high) if light else f(h)    # light looks are tinted towards the accent instead of lit up by it
    d = np.hypot((x - CX) / 1.25, y - CY); base += tint(acc) * (np.exp(-(d / 900) ** 2) * .10)[..., None]
    # two slow light bands so the empty side isn't flat
    for cx, amp, wid, slope in ((2700, .050, 520, .55), (3500, .035, 380, .55)):
        base += tint(mix(acc, '#3d6fa8', .45)) * (amp * np.exp(-(((x - cx) + (y - H / 2) * slope) / wid) ** 2) * (1 - .55 * y / H))[..., None]
    gl, ga = raster(svg(acc, warm, 'glow')); ln, al = raster(svg(acc, warm, 'lines')); k = .62 if light else .9
    if light:
        soft = np.concatenate([gl, ga], -1); wide, near = (np.stack([blur(soft[..., i], r) for i in range(4)], -1) for r in (70, 18))
        out = base * (1 - wide[..., 3:] * .16 - near[..., 3:] * .12) + wide[..., :3] * .16 + near[..., :3] * .12
    else:
        out = base + blur(gl, 70) * .42 + blur(gl, 18) * .30
    out = out * (1 - al * k) + ln * k
    out += (np.random.default_rng(7).random((H, W, 1), np.float32) - .5) * (2.2 / 255)
    im = Image.fromarray(np.clip(out * 255 + .5, 0, 255).astype('uint8'))
    o = DIST / 'backgrounds'; o.mkdir(parents=True, exist_ok=True)
    im.save(o / f'{name}.jpg', quality=94, subsampling=0); print(name, (o / f'{name}.jpg').stat().st_size // 1024, 'KB')

if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool: list(pool.map(make, LOOKS, LOOKS.values()))
