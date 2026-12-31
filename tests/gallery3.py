import gi, sys; gi.require_version('Gtk','3.0')
from gi.repository import Gtk, GLib
w=Gtk.Window(title='Controls (GTK 3)'); w.set_default_size(900,620); w.connect('destroy',Gtk.main_quit)
if '--csd' in sys.argv:
    hb=Gtk.HeaderBar(title='Controls (GTK 3)',show_close_button=True); b=Gtk.Button.new_from_icon_name('open-menu-symbolic',4); hb.pack_end(b); w.set_titlebar(hb)
v=Gtk.Box(orientation=1); w.add(v)
mb=Gtk.MenuBar(); [mb.append(Gtk.MenuItem(label=t)) for t in ('File','Edit','View','Help')]; v.pack_start(mb,0,0,0)
tb=Gtk.Toolbar(); tb.get_style_context().add_class('primary-toolbar')
for i in ('document-new-symbolic','document-open-symbolic','edit-undo-symbolic'): tb.insert(Gtk.ToolButton(icon_name=i),-1)
v.pack_start(tb,0,0,0)
nb=Gtk.Notebook(margin=12); v.pack_start(nb,1,1,0); g=Gtk.Grid(row_spacing=10,column_spacing=14,margin=16); nb.append_page(g,Gtk.Label(label='Widgets')); nb.append_page(Gtk.Label(label='x'),Gtk.Label(label='Second'))
def row(r,*ws):
    b=Gtk.Box(spacing=10); [b.pack_start(x,0,0,0) for x in ws]; g.attach(b,0,r,1,1)
def B(t,*c,**k):
    b=Gtk.Button(label=t,**k); [b.get_style_context().add_class(x) for x in c]; return b
row(0,B('Normal'),B('Suggested','suggested-action'),B('Destructive','destructive-action'),B('Disabled',sensitive=False),Gtk.ToggleButton(label='Toggled',active=True),Gtk.LinkButton(uri='http://x',label='Link'))
row(1,Gtk.Entry(text='Editable text'),Gtk.Entry(placeholder_text='Placeholder'),Gtk.Entry(text='Disabled',sensitive=False))
c=Gtk.ComboBoxText(); [c.append_text(t) for t in ('One','Two')]; c.set_active(0)
row(2,c,Gtk.SpinButton.new_with_range(0,99,1),Gtk.CheckButton(label='Checked',active=True),Gtk.CheckButton(label='Off'),Gtk.CheckButton(label='Mixed',inconsistent=True),Gtk.CheckButton(label='Dis',active=True,sensitive=False))
r1=Gtk.RadioButton(label='Radio on'); r2=Gtk.RadioButton(label='Radio off',group=r1); row(3,r1,r2,Gtk.Switch(active=True),Gtk.Switch(),Gtk.Spinner(active=True))
s=Gtk.Scale.new_with_range(0,0,100,1); s.set_value(60); s.set_size_request(260,-1); p=Gtk.ProgressBar(fraction=.45,show_text=True); p.set_size_request(200,-1); l=Gtk.LevelBar(value=.7); l.set_size_request(120,-1); row(4,s,p,l)
ls=Gtk.ListStore(str,str); [ls.append(x) for x in (('report.odt','Today'),('photo.jpg','Yesterday'),('notes.txt','Monday'),('budget.ods','Friday'))]
t=Gtk.TreeView(model=ls); [t.append_column(Gtk.TreeViewColumn(n,Gtk.CellRendererText(),text=i)) for i,n in enumerate(('Name','Changed'))]; t.get_selection().select_path(1)
sw=Gtk.ScrolledWindow(hexpand=True,vexpand=True,shadow_type=1); sw.add(t); g.attach(sw,0,5,1,1)
ib=Gtk.Box()
for k,m in ((0,'Info bar'),(1,'Warning bar'),(3,'Error bar')):
    i=Gtk.InfoBar(message_type=k); i.get_content_area().add(Gtk.Label(label=m)); ib.pack_start(i,1,1,0)
v.pack_start(ib,0,0,0); w.show_all(); Gtk.main()
