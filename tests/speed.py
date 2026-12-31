import sys,time,gi; from pathlib import Path
gi.require_version('Gtk','3.0'); from gi.repository import Gtk
def t(p):
    r=[]
    for _ in range(15):
        a=time.perf_counter(); c=Gtk.CssProvider(); c.load_from_path(p); r.append((time.perf_counter()-a)*1000)
    return sorted(r)[7]
for n,p in (('Arclight','dist/themes/Arclight'),('your current GTK 3 theme',str(Path.home()/'.themes/GitHub-Dark-Default')),('Mint-Y-Dark (stock)','/usr/share/themes/Mint-Y-Dark')): print(f'{n:26} {t(p+"/gtk-3.0/gtk.css"):6.1f} ms to load')
