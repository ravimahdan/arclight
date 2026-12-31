import gi,sys; gi.require_version('Gdk','3.0'); gi.require_version('CinnamonDesktop','3.0')
from gi.repository import Gdk,Gio,CinnamonDesktop as C
b=C.BG(); b.load_from_preferences(Gio.Settings.new('org.cinnamon.desktop.background')); r=Gdk.get_default_root_window(); s=Gdk.Screen.get_default()
C.BG.set_surface_as_root(s,b.create_surface(r,r.get_width(),r.get_height(),True)); Gdk.flush()
