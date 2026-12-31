import sys, gi; gi.require_version('Gdk','3.0')
from gi.repository import Gdk
r=Gdk.get_default_root_window(); Gdk.pixbuf_get_from_window(r,0,0,r.get_width(),r.get_height()).savev(sys.argv[1],'png',[],[])
