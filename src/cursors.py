#!/usr/bin/env python3
"""Arclight pointers: Mint's Bibata-Modern-Ice (GPL-3+) in the theme's colours. Shapes, hot spots and animation timing are untouched."""
import os
import shutil
import struct
from pathlib import Path

import numpy as np

from palette import DIST, LOOKS, SURFACE, mix, rgb

SRC = Path('/usr/share/icons/Bibata-Modern-Ice/cursors')
SIZES = {24, 32, 40, 48, 64, 96}                          # apps pick the nearest; leaving the rest out saves half the space
IMAGE = 0xfffd0002


def images(data):
    """Every picture in an Xcursor file: its 9-number header (size, width, height, hot spot, delay) and its pixels."""
    if data[:4] != b'Xcur':
        raise ValueError('not an Xcursor file')
    count = struct.unpack_from('<I', data, 12)[0]
    for i in range(count):
        kind, size, at = struct.unpack_from('<III', data, 16 + 12 * i)
        if kind == IMAGE:
            head = struct.unpack_from('<9I', data, at)
            w, h = head[4], head[5]
            yield size, head, np.frombuffer(data, '<u1', w * h * 4, at + 36).reshape(h, w, 4)


def paint(px, fill, edge):
    """Every colour is some white + some black + a pure colour. White becomes `fill` and black becomes `edge`; the pure part
    (the spinner, the red "no") stays, so soft edges stay soft everywhere."""
    p = px.astype(np.float32)
    alpha = p[..., 3:]
    c = np.divide(p[..., :3], alpha, out=np.zeros_like(p[..., :3]), where=alpha > 0)      # stored premultiplied, blue first
    lo, hi = c.min(-1, keepdims=True), c.max(-1, keepdims=True)
    new = (c - lo) + lo * np.array(rgb(fill)[::-1]) / 255 + (1 - hi) * np.array(rgb(edge)[::-1]) / 255
    out = p.copy()
    out[..., :3] = np.minimum(new * alpha, alpha)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def pack(pics):
    head, body, at = struct.pack('<4sIII', b'Xcur', 16, 0x10000, len(pics)), b'', 16 + 12 * len(pics)
    for size, h, px in pics:
        head += struct.pack('<III', IMAGE, size, at + len(body))
        body += struct.pack('<9I', *h) + px.tobytes()
    return head + body


def build(name, fill, edge, out):
    out.mkdir(parents=True)
    for f in sorted(SRC.iterdir()):
        if f.is_symlink():
            (out / f.name).symlink_to(os.readlink(f))
        else:
            (out / f.name).write_bytes(pack([(s, h, paint(px, fill, edge)) for s, h, px in images(f.read_bytes()) if s in SIZES]))
    print(name, len(list(out.iterdir())), 'pointers')


if __name__ == '__main__':
    for n, a in LOOKS.items():
        target = DIST / 'icons' / n / 'cursors'
        shutil.rmtree(target, ignore_errors=True)
        if a['light']:                                    # the pointer is readable on both, so light looks share it
            target.symlink_to(Path('..') / a['dark'] / 'cursors')
            continue
        build(n, mix(SURFACE['bright'], a['bright'], .16), a['fill'], target)      # pale, so it never hides on a folder of the same accent
