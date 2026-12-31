import gi; gi.require_version('Gtk','4.0'); gi.require_version('Adw','1')
from gi.repository import Gtk, Adw
def act(a):
    w=Adw.ApplicationWindow(application=a,title='Settings (libadwaita)',default_width=720,default_height=620)
    tv=Adw.ToolbarView(); hb=Adw.HeaderBar(); hb.pack_start(Gtk.Button(icon_name='list-add-symbolic')); hb.pack_end(Gtk.MenuButton(icon_name='open-menu-symbolic')); tv.add_top_bar(hb)
    p=Adw.PreferencesPage(); g=Adw.PreferencesGroup(title='Appearance',description='Every row type'); p.add(g)
    g.add(Adw.SwitchRow(title='Night light',subtitle='Warmer after sunset',active=True)); g.add(Adw.SwitchRow(title='Off switch'))
    g.add(Adw.ComboRow(title='Accent',model=Gtk.StringList.new(['Arc','Ember']))); g.add(Adw.EntryRow(title='Name',text='Workstation')); g.add(Adw.SpinRow.new_with_range(0,10,1))
    g2=Adw.PreferencesGroup(title='Actions'); p.add(g2); b=Gtk.Box(spacing=10,margin_top=6)
    for t,c in (('Normal',None),('Suggested','suggested-action'),('Destructive','destructive-action'),('Flat','flat'),('Pill','pill')):
        x=Gtk.Button(label=t); c and x.add_css_class(c); b.append(x)
    g2.add(b); q=Gtk.ProgressBar(fraction=.6,margin_top=16); g2.add(q); s=Gtk.Scale.new_with_range(0,0,100,1); s.set_value(40); g2.add(s)
    tv.set_content(p); w.set_content(tv); w.present()
a=Adw.Application(application_id='x.arclight.Gallery'); a.connect('activate',act); a.run()
