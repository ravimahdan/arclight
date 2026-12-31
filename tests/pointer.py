"""Asks the X server which pointer it is showing right now, and which of our themes it belongs to. usage: pointer.py LABEL EXPECTED-THEME EXPECTED-SIZE"""
import ctypes as C, sys; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / 'src')); import cursors as K
class Cur(C.Structure): _fields_ = [('x', C.c_short), ('y', C.c_short), ('w', C.c_ushort), ('h', C.c_ushort), ('xhot', C.c_ushort), ('yhot', C.c_ushort), ('serial', C.c_ulong), ('pixels', C.POINTER(C.c_ulong)), ('atom', C.c_ulong), ('name', C.c_char_p)]
X = C.CDLL('libX11.so.6'); F = C.CDLL('libXfixes.so.3'); X.XOpenDisplay.restype = C.c_void_p; F.XFixesGetCursorImage.restype = C.POINTER(Cur); F.XFixesGetCursorImage.argtypes = [C.c_void_p]
d = X.XOpenDisplay(None); a = C.c_int(); F.XFixesQueryExtension(C.c_void_p(d), C.byref(a), C.byref(a)); c = F.XFixesGetCursorImage(d).contents
px = [c.pixels[i] & 0xffffffff for i in range(c.w * c.h)]; found = 'something else'
for t in ('Arclight', 'Arclight-Ember'):
    for f in (R / 'dist/icons' / t / 'cursors').iterdir():
        if not f.is_symlink() and any(h[4] == c.w and h[5] == c.h and p.copy().view('<u4').ravel().tolist() == px for s, h, p in K.images(f.read_bytes())): found = f'{t}/{f.name}'
ok = found.startswith(sys.argv[2] + '/') and c.w == int(sys.argv[3]); print(f"{'pointer ok ' if ok else 'POINTER WRONG'}  {sys.argv[1]}: {found}, {c.w} px"); sys.exit(not ok)
