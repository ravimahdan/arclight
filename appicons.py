"""Arclight's icons for the apps on this computer. App logos are read from the apps themselves and restyled here, for this account only;
   none are shipped with the theme. The symbols in dist/app-icons are Arclight's own drawings."""
import colorsys
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

HOME = Path.home()
STYLES = {'lit': "each app's symbol in its own colour, on a quiet tile", 'one': 'every symbol in the accent colour', 'full': "tiles in each app's full colours", 'plain': 'no tiles: Papirus drawings and the original logos'}
ACCENTS = {'arc': ('#5cc4d8', '#0f6b80'), 'ember': ('#e0ab66', '#885716'), 'fern': ('#69c287', '#256f3e'),      # on dark, on light
           'iris': ('#bb9cf1', '#734aba'), 'rose': ('#ea90b4', '#aa3664'), 'cobalt': ('#84acf1', '#2b5fb7')}
SLATE, PAPER = ('#2a3b4d', '#1b2634'), ('#fbfdfe', '#dde6ec')      # the quiet tile, top and bottom
PALE, INK = (222, 231, 239), (44, 59, 72)                 # for logos without a colour of their own, on slate and on paper
SIZES = (16, 24, 32, 48, 64, 128, 256)
N = 256                                                   # everything is drawn at this size, then scaled down
EDGE, CORNER = 16, 54                                     # the tile: 56 of 64, like the symbols that are shipped
PAPIRUS = Path('/usr/share/icons/Papirus')
VERSION = 5                                               # raise it when the drawing changes, so that everyone's icons are made anew


# ---------------------------------------------------------------- finding the apps and their logos

def data_dirs():
    found = [HOME / '.local/share', HOME / '.local/share/flatpak/exports/share', *map(Path, os.environ.get('XDG_DATA_DIRS', '').split(':')),
             Path('/usr/local/share'), Path('/usr/share'), Path('/var/lib/flatpak/exports/share')]
    return list(dict.fromkeys(d for d in found if d.is_absolute()))


def wanted():
    """Icon names of the installed apps. Icons given as a file path can't be themed, so those apps keep theirs."""
    names = set()
    for d in data_dirs():
        for f in (d / 'applications').rglob('*.desktop'):
            try:
                names |= set(re.findall(r'^Icon[ \t]*=[ \t]*([\w.+@ -]*[\w+@-])', f.read_text(encoding='utf-8', errors='replace'), re.M))
            except OSError:
                pass                                      # a link to an app that has been removed
    names = {re.sub(r'\.(png|svg|xpm)$', '', n) for n in names}
    return {n for n in names if not re.search(r'-symbolic$|^(nm|network|security|battery|audio|dialog)-', n)}      # those show a state, and the desktop colours them


def own_logos():
    """For every icon name, the biggest picture the app brought along; drawings before pixels."""
    best = {}
    places = [(d / 'icons', d / 'pixmaps') for d in data_dirs()] + [(HOME / '.icons', None)]
    for icons, loose in places:
        files = [(f, f.parent.parent.name) for f in (icons / 'hicolor').glob('*/apps/*')]
        files += [(f, '') for d in (icons, loose) if d for f in d.glob('*.*')]
        for f, size in files:
            if f.suffix not in ('.svg', '.svgz', '.png', '.xpm') or not f.is_file():
                continue
            n = 10000 if f.suffix in ('.svg', '.svgz') else int(re.match(r'\d*', size).group() or 1) * (2 if '@2' in size else 1)
            if n > best.get(f.stem, (0, None))[0]:
                best[f.stem] = (n, f)
    return {name: f for name, (_, f) in best.items()}


def papirus():
    """Icon name -> drawing, and the names that mean something other than an app (devices, actions), which are left alone."""
    apps, other = {}, set()
    for f in PAPIRUS.glob('64x64/*/*.svg'):
        if f.parent.name in ('apps', 'categories'):
            apps.setdefault(f.stem, f)
        else:
            other.add(f.stem)
    for f in PAPIRUS.glob('[1-4]*/*/*.svg'):
        if f.parent.name not in ('apps', 'categories', 'panel') and f.stem not in apps:
            other.add(f.stem)
    return apps, other - set(apps)


# ---------------------------------------------------------------- drawing

def load(f):
    """The logo without its empty margins."""
    from PIL import Image
    if f.suffix in ('.svg', '.svgz'):
        import gi
        gi.require_version('GdkPixbuf', '2.0')
        from gi.repository import GdkPixbuf
        p = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(f), 384, 384, True).add_alpha(False, 0, 0, 0)
        im = Image.frombytes('RGBA', (p.get_width(), p.get_height()), p.get_pixels(), 'raw', 'RGBA', p.get_rowstride())
    else:
        im = Image.open(f).convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 if a > 90 else 0).getbbox()      # soft shadows don't count
    return im.crop(box) if box else None


def fit(im, size, canvas=N):
    from PIL import Image
    k = size / max(im.size)
    w, h = (max(1, round(v * k)) for v in im.size)
    out = Image.new('RGBa', (canvas, canvas))             # premultiplied, so that see-through edges don't turn dark
    out.paste(im.convert('RGBa').resize((w, h), Image.LANCZOS), ((canvas - w) // 2, (canvas - h) // 2))
    return out.convert('RGBA')


def share_of(mask):
    return mask.histogram()[255] / (mask.width * mask.height)


def base_plate(im):
    """The colour of the solid disc or square many logos sit on; 'picture' if a square is filled edge to edge; or None."""
    from PIL import Image, ImageChops, ImageFilter, ImageStat
    w, h = im.size
    if not .78 < w / h < 1.28:
        return None
    small = im.resize((96, 96), Image.LANCZOS)
    solid = small.getchannel('A').point(lambda a: 255 if a > 200 else 0)
    cover = share_of(solid)
    if cover < .72 or (cover < .86 and not .93 < w / h < 1.08):
        return None
    padded = Image.new('L', (110, 110))
    padded.paste(solid, (7, 7))
    crop = lambda k: padded.filter(ImageFilter.MinFilter(k)).crop((7, 7, 103, 103))
    ring = ImageChops.subtract(crop(5), crop(13))
    if share_of(ring) < .03:
        return None
    rgb = small.convert('RGB')
    colour = tuple(ImageStat.Stat(rgb, ring).median)
    off = ImageChops.difference(rgb, Image.new('RGB', rgb.size, colour)).split()
    off = ImageChops.lighter(ImageChops.lighter(off[0], off[1]), off[2])
    near = ImageChops.darker(off.point(lambda v: 255 if v < 46 else 0), ring)
    if near.histogram()[255] > .78 * ring.histogram()[255]:
        return colour
    return 'picture' if cover > .93 else None


def look_of(key):
    """'fern-light' -> its accent colour, and whether it is a light look."""
    light = key.endswith('-light')
    return ACCENTS[key.removesuffix('-light')][light], light


def tiles(symbols, style, key):
    """Arclight's own symbols as finished drawings: the same tile as Painter makes, 56 of 64, corner 13.5."""
    accent, light = look_of(key)
    out = {}
    for name, (hue, drawing) in symbols['drawings'].items():
        colour, (top, low), edge = symbols['colours'][hue][light], PAPER if light else SLATE, accent
        if style == 'one':
            colour = accent
        if style == 'full':
            h, _, s = hls(rgb(symbols['colours'][hue][0]))
            top, low = ('#%02x%02x%02x' % rgb8(h, v, min(s, .52)) for v in (.43, .34))
            colour, edge = '#f4f8fb', low if light else '#dfeaf2'
        out[name] = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs>'
                     f'<linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient>'
                     f'<linearGradient id="e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{edge}" stop-opacity=".8"/><stop offset="1" stop-color="{edge}" stop-opacity=".2"/></linearGradient></defs>'
                     '<rect x="4" y="4" width="56" height="56" rx="13.5" fill="url(#t)"/><rect x="4.5" y="4.5" width="55" height="55" rx="13" fill="none" stroke="url(#e)"/>'
                     f'<g transform="translate(12.5 12.5) scale(1.625)">{drawing.replace("COLOUR", colour)}</g></svg>\n')
    return out


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hls(c):
    return colorsys.rgb_to_hls(*(v / 255 for v in c))


def rgb8(h, l, s):
    return tuple(round(255 * min(1, max(0, v))) for v in colorsys.hls_to_rgb(h, min(1, max(0, l)), min(1, max(0, s))))


def vivid(c):
    _, l, s = hls(c)
    return s * (1 - abs(2 * l - 1))


def glow(c, light=False):
    """A colour that reads well on the quiet tile, without glaring."""
    h, l, s = hls(c)
    if light:
        return INK if vivid(c) < .16 else rgb8(h, min(max(l, .26), .40), min(s, .80))
    return PALE if vivid(c) < .16 else rgb8(h, min(max(l, .62), .80), min(s, .78))


class Painter:
    """Draws tiles in one style and look."""

    def __init__(self, style, key):
        from PIL import Image, ImageChops, ImageDraw
        accent, self.light = look_of(key)
        self.style, self.accent = style, rgb(accent)
        big = Image.new('L', (N * 4, N * 4))
        inner = big.copy()
        ImageDraw.Draw(big).rounded_rectangle([EDGE * 4, EDGE * 4, (N - EDGE) * 4 - 1, (N - EDGE) * 4 - 1], CORNER * 4, fill=255)
        e = EDGE + 4
        ImageDraw.Draw(inner).rounded_rectangle([e * 4, e * 4, (N - e) * 4 - 1, (N - e) * 4 - 1], (CORNER - 4) * 4, fill=255)
        self.tile = big.resize((N, N), Image.LANCZOS)
        fade = Image.linear_gradient('L').resize((N, N)).point(lambda v: round(205 - v * .62))
        self.rim = ImageChops.multiply(ImageChops.subtract(self.tile, inner.resize((N, N), Image.LANCZOS)), fade)
        self.slate = self.shade(*map(rgb, PAPER if self.light else SLATE))

    def shade(self, top, bottom):
        from PIL import Image
        g = Image.linear_gradient('L').resize((N, N))
        return Image.merge('RGB', [g.point(lambda v, a=a, b=b: round(a + (b - a) * v / 255)) for a, b in zip(top, bottom)])

    def finish(self, face, rim):
        from PIL import Image
        face.paste(Image.new('RGB', (N, N), rim), (0, 0), self.rim)
        face.putalpha(self.tile)
        return face

    def draw(self, im):
        plate = base_plate(im)
        if self.style == 'full':
            return self.full(im, plate)
        if plate and plate != 'picture':
            made = self.lift_off(im, plate)
            if made:
                return made
        face = self.slate.copy()
        logo = fit(im, 172)
        if self.style == 'one':
            logo = self.one_colour(logo)
        else:
            logo = self.readable(logo)
        face.paste(logo, (0, 0), logo)
        return self.finish(face, self.accent)

    def full(self, im, plate):
        if not plate:
            face = self.slate.copy()
            logo = self.readable(fit(im, 172))
            face.paste(logo, (0, 0), logo)
            return self.finish(face, self.accent)
        logo = fit(im, 250)
        if plate == 'picture':
            face = self.slate.copy()
        else:
            h, l, s = hls(plate)
            face = self.shade(rgb8(h, l * 1.03, s), rgb8(h, l * .97, s))
            logo = fit(im, 226)
            marks = self.marks(logo, plate, 26, 9)
            if share_of(marks.point(lambda v: 255 if v > 90 else 0)) < .015:
                logo = fit(im, 250)                       # hardly anything stands out from the plate: show the logo as it is
            else:
                logo.putalpha(marks)
        face.paste(logo, (0, 0), logo)
        face = face.point(lambda v: round(v * .94))       # a little under full brightness, for the eyes
        return self.finish(face, self.accent if self.light else tuple(min(255, v + 50) for v in self.accent))

    def marks(self, logo, plate, low, inset):
        """Mask of what is drawn on the plate: everything that differs from the plate's own colour."""
        from PIL import Image, ImageChops, ImageFilter
        off = ImageChops.difference(logo.convert('RGB'), Image.new('RGB', logo.size, plate)).split()
        off = ImageChops.lighter(ImageChops.lighter(off[0], off[1]), off[2])
        solid = logo.getchannel('A').point(lambda a: 255 if a > 235 else 0)
        for _ in range(inset // 3):
            solid = solid.filter(ImageFilter.MinFilter(7))
        off = ImageChops.multiply(off, solid.filter(ImageFilter.GaussianBlur(1.5)))
        seen = off.histogram()
        total, count, high = sum(seen[low:]), 0, 255
        for v in range(255, low, -1):                     # the level that a fifth of the drawing reaches counts as fully lit
            count += seen[v]
            if count > total * .2:
                high = v
                break
        return off.point(lambda v: max(0, min(255, round((v - low) * 255 / max(high * .92 - low, 18)))))

    def lift_off(self, im, plate):
        """Take the drawing off its plate and light it up on the quiet tile."""
        from PIL import Image, ImageStat
        logo = fit(im, 240)
        mask = self.marks(logo, plate, 26, 12)
        core = mask.point(lambda v: 255 if v > 150 else 0)
        box = core.getbbox()
        if not box or not .012 < share_of(core) < .62:
            return None
        rgb = logo.convert('RGB')
        stat = ImageStat.Stat(rgb, core)
        middle = tuple(stat.median)
        if self.style == 'one':
            paint = Image.new('RGB', (N, N), self.accent)
        elif max(stat.stddev) > 40 and (vivid(middle) > .2 or max(stat.stddev) > 62):
            paint = self.brighten(rgb, core)              # a drawing in several colours keeps them
        else:
            paint = Image.new('RGB', (N, N), glow(plate if vivid(plate) > vivid(middle) else middle, self.light))
        drawing = paint.convert('RGBA')
        drawing.putalpha(mask)
        faint = mask.point(lambda v: 255 if v > 20 else 0).getbbox()
        drawing = drawing.crop(faint)
        drawing = fit(drawing, min(158, max(drawing.size) * 1.25))
        face = self.slate.copy()
        face.paste(drawing, (0, 0), drawing)
        return self.finish(face, self.accent)

    def brighten(self, rgb, where):
        from PIL import ImageStat
        light = ImageStat.Stat(rgb.convert('L'), where).mean[0] if where.getbbox() else 255 * (not self.light)
        if self.light:
            gain = min(1, max(.55, 152 / max(light, 1)))
            return rgb.point(lambda v: round(v * gain)) if gain < .98 else rgb
        gain = min(2.2, max(1, 118 / max(light, 1)))
        return rgb.point(lambda v: min(255, round(v * gain + (gain - 1) * 45))) if gain > 1.02 else rgb

    def readable(self, logo):
        """Very dark logos would vanish on slate: colourful ones are brightened, black ones turn light. On paper, the other way round."""
        from PIL import Image, ImageStat
        solid = logo.getchannel('A').point(lambda a: 255 if a > 128 else 0)
        rgb = logo.convert('RGB')
        st = ImageStat.Stat(rgb, solid)
        light = ImageStat.Stat(rgb.convert('L'), solid)
        if light.mean[0] < 176 if self.light else light.mean[0] > 92:
            return logo
        seen = rgb.convert('L').histogram(solid)
        if self.light and sum(seen[:165]) > .16 * sum(seen):
            return logo                                   # enough dark detail to stand out as it is
        if vivid(st.median) < .16 and light.stddev[0] < 34:
            out = Image.new('RGBA', logo.size, (*(INK if self.light else PALE), 255))
        else:
            out = self.brighten(rgb, solid).convert('RGBA')
        out.putalpha(logo.getchannel('A'))
        return out

    def one_colour(self, logo):
        from PIL import Image
        solid = logo.getchannel('A').point(lambda a: 255 if a > 128 else 0)
        grey = logo.convert('L')
        seen = grey.histogram(solid)
        total, count, low, high = sum(seen), 0, 0, 255
        for v in range(256):
            count += seen[v]
            if count <= total * .05:
                low = v
            if count <= total * .95:
                high = v
        flat = high - low < 28 or (low > 200 if self.light else high < 80)      # one shade, or a black logo (a white one on paper)
        part = lambda v: 1 if flat else max(0, min(1, (high - v if self.light else v - low) / (high - low)))
        mean = sum(part(v) * seen[v] for v in range(256)) / max(total, 1)
        if mean < .2:                                     # a dark logo with small light details: turn it round
            level = lambda v: 1 - .8 * part(v)
        else:
            level = lambda v: part(v) ** (.65 if mean < .45 else 1)
        weak, full = ([a + (240 - a) * .60 for a in self.accent], self.accent) if self.light else ([a * .42 for a in self.accent], [min(255, a * .9 + 34) for a in self.accent])
        out = Image.merge('RGB', [grey.point(lambda v, w=w, f=f: round(w + (f - w) * level(v))) for w, f in zip(weak, full)]).convert('RGBA')
        out.putalpha(logo.getchannel('A'))
        return out


def plain(im, name, out):
    """The original logo, only resized to match the Papirus icons beside it."""
    for s in SIZES[1:]:
        if s * .875 > max(im.size) * 1.2:
            break                                         # never blow a small picture up
        fit(im, round(s * .875), s).save(out / f'{s}x{s}/apps/{name}.png')


# ---------------------------------------------------------------- the icon set

def index(name):
    dirs = [f'{s}x{s}/apps' for s in SIZES] + ['scalable/apps']
    text = f'[Icon Theme]\nName={name}\nComment=Arclight app icons\nHidden=true\nDirectories=' + ','.join(dirs) + '\n'      # no Inherits: it would pull hicolor in ahead of Papirus
    for s in SIZES:
        text += f'\n[{s}x{s}/apps]\nContext=Applications\nSize={s}\n' + {64: 'Type=Scalable\nMinSize=49\nMaxSize=96\n', 256: 'Type=Scalable\nMinSize=129\nMaxSize=512\n'}.get(s, 'Type=Threshold\n')
    return text + '\n[scalable/apps]\nContext=Applications\nSize=64\nType=Scalable\nMinSize=8\nMaxSize=512\n'


def make(target, style, key, pack, known):
    """Fill `target` with icons for the installed apps. Icons made earlier are reused, so only new apps cost time.
       Returns (symbols of our own, restyled logos, whether anything changed)."""
    symbols, drawings = {}, {}
    if style != 'plain':
        own = json.loads((pack / 'symbols.json').read_text())
        symbols, drawings = own['names'], tiles(own, style, key)
    drawn, other = papirus()
    logos = own_logos()
    jobs = {}
    for n in sorted(wanted()):
        if n in symbols or n in other:
            continue
        f = drawn.get(n) or drawn.get(known.get(n))
        if style == 'plain' and n in drawn:
            continue                                      # Papirus itself shows it
        f = f or logos.get(n)
        if f and f.is_file():
            st = f.stat()
            jobs[n] = (f, hashlib.sha256(repr((VERSION, style, key, str(f), st.st_mtime_ns, st.st_size)).encode()).hexdigest())
    state = {'icons': {n: k for n, (_, k) in jobs.items()}, 'symbols': hashlib.sha256(repr((VERSION, style, key, sorted(symbols.items()), sorted(drawings.items()))).encode()).hexdigest()}
    mark = target / 'made-from.json'
    try:
        before = json.loads(mark.read_text())
    except (OSError, ValueError):
        before = {'icons': {}}
    if before == state:
        return len(symbols), len(jobs), False
    tmp = target.with_name(target.name + '.arclight-new')
    shutil.rmtree(tmp, ignore_errors=True)
    for s in (*(f'{s}x{s}' for s in SIZES), 'scalable'):
        (tmp / s / 'apps').mkdir(parents=True)
    for n, g in symbols.items():
        (tmp / f'scalable/apps/{n}.svg').write_text(drawings[g])
    painter = None if style == 'plain' else Painter(style, key)
    done = 0
    for n, (f, made) in jobs.items():
        if before['icons'].get(n) == made:
            for old in target.glob(f'*/apps/{n}.*'):
                shutil.copyfile(old, tmp / old.relative_to(target))
            done += 1
            continue
        try:
            if style == 'plain' and PAPIRUS in f.parents:
                shutil.copyfile(f, tmp / f'scalable/apps/{n}.svg')
            else:
                im = load(f)
                if im is None:
                    continue
                if style == 'plain':
                    plain(im, n, tmp)
                else:
                    tile = painter.draw(im).convert('RGBa')
                    for s in SIZES:
                        tile.resize((s, s), 1).convert('RGBA').save(tmp / f'{s}x{s}/apps/{n}.png')
            done += 1
        except Exception:                                 # one broken picture must not stop the rest; that app keeps its own icon
            for x in tmp.glob(f'*/apps/{n}.*'):
                x.unlink()
    (tmp / 'index.theme').write_text(index(target.name))
    (tmp / 'made-from.json').write_text(json.dumps(state))
    if target.is_symlink():
        target.unlink()
    shutil.rmtree(target, ignore_errors=True)
    tmp.rename(target)
    return len(symbols), done, True
