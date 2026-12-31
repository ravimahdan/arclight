"""Arclight's own symbols, drawn for this theme on a 24 x 24 grid. No logos and nothing traced from another icon set.
   Each entry: colour, shapes. A shape is a stroked path, or  f: filled path   t: tinted path   c:x,y,r circle   C: dot   r:x,y,w,h,corner box   R: solid box"""

HUES = dict(c='#5cc4d8', b='#74a9ee', g='#7ccb98', y='#e0b060', r='#e58585', p='#b196ea', w='#d5e2ec')
HUES_LIGHT = dict(c='#0f6b80', b='#2d62ad', g='#256f3e', y='#8a5a10', r='#b03a3a', p='#6f4bb5', w='#3c4d5b')
FOLDER = 'M3.5 7v11A1.5 1.5 0 0 0 5 19.5h14a1.5 1.5 0 0 0 1.5-1.5V9A1.5 1.5 0 0 0 19 7.5h-7L9.7 5H5A1.5 1.5 0 0 0 3.5 6.5z'
SHIELD = 'M12 3.5l7.5 2.7V12c0 4.3-3 7-7.5 8.7C7.5 19 4.5 16.3 4.5 12V6.2z'
SHEET = 'M14 3.5H6.5A1.5 1.5 0 0 0 5 5v14a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 19V8.5z'

GLYPHS = {
    'files': ('c', ['t:' + FOLDER, FOLDER, 'M9 14h6']),
    'terminal': ('g', ['M4 6.5l5.5 5.5L4 17.5', 'M12 18h8']),
    'settings': ('c', ['M4 7h8.8M17.2 7H20M4 12h2.8M11.2 12H20M4 17h8.8M17.2 17H20', 'c:15,7,2.2', 'c:9,12,2.2', 'c:15,17,2.2']),
    'calculator': ('y', ['r:5,3,14,18,2.6', 'R:8,6,8,3.6,.9', 'C:8.9,13.4,1.1', 'C:12,13.4,1.1', 'C:15.1,13.4,1.1', 'C:8.9,17,1.1', 'C:12,17,1.1', 'C:15.1,17,1.1']),
    'editor': ('b', ['r:5,3.5,14,17,2.3', 'M8.5 8h7M8.5 12h7M8.5 16h4']),
    'calendar': ('r', ['r:4,5,16,15.5,2.6', 'M4 10h16M8.5 3v4M15.5 3v4', 'R:13.2,13.2,3.6,3.6,.8']),
    'store': ('g', ['M5.6 8h12.8l1 11.2a1.3 1.3 0 0 1-1.3 1.4H5.9a1.3 1.3 0 0 1-1.3-1.4z', 'M8.6 11V7.2a3.4 3.4 0 0 1 6.8 0V11']),
    'update': ('g', ['c:12,12,8.5', 'M12 16.2V8.4M8.6 11.6L12 8.2l3.4 3.4']),
    'monitor': ('g', ['M3 13h4l2.6-7 4 12.5 2.8-7.5 1.2 2H21']),
    'screenshot': ('p', ['M4 8.5V6a2 2 0 0 1 2-2h2.5M15.5 4H18a2 2 0 0 1 2 2v2.5M20 15.5V18a2 2 0 0 1-2 2h-2.5M8.5 20H6a2 2 0 0 1-2-2v-2.5', 'c:12,12,3.2']),
    'archive': ('y', ['r:3.5,4,17,5,1.3', 'M5.2 9v9.5A1.6 1.6 0 0 0 6.8 20h10.4a1.6 1.6 0 0 0 1.6-1.5V9', 'M10 13h4']),
    'image': ('p', ['r:3.5,4.5,17,15,2.6', 'c:8.6,9.4,1.6', 'M4 17l5-4.6 3.4 3 3.6-4.2 4.4 5']),
    'music': ('p', ['M9 17.4V5.6l10-2v11.8', 'c:6.5,17.4,2.5', 'c:16.5,15.4,2.5']),
    'video': ('r', ['r:3,5,18,14,2.8', 'f:M10 8.8v6.4l5.4-3.2z']),
    'camera': ('p', ['M5 8.3h2.8L9.3 6h5.4l1.5 2.3H19A1.5 1.5 0 0 1 20.5 9.8v8A1.5 1.5 0 0 1 19 19.3H5a1.5 1.5 0 0 1-1.5-1.5v-8A1.5 1.5 0 0 1 5 8.3z', 'c:12,13.5,3.2']),
    'disk': ('b', ['r:3.5,4,17,16,2.6', 'M3.5 14.5h17', 'C:16.8,17.3,1.1', 'M7 17.3h5']),
    'usage': ('b', ['M11 4.5A8.2 8.2 0 1 0 19.5 13H11z', 'M14.5 3.5a7 7 0 0 1 6 6h-6z']),
    'printer': ('w', ['M7 9V4h10v5', 'M7 17H5a1.5 1.5 0 0 1-1.5-1.5v-5A1.5 1.5 0 0 1 5 9h14a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 19 17h-2', 'r:7,14,10,6.5,1']),
    'scanner': ('w', ['r:3.5,13,17,6.5,1.7', 'M5 9.5l14-4.5', 'M7 16.3h5']),
    'network': ('b', ['c:12,5.5,2.3', 'c:5.5,18,2.3', 'c:18.5,18,2.3', 'M11 7.7l-4.4 8.2M13 7.7l4.4 8.2M7.9 18h8.2']),
    'wifi': ('b', ['M3.5 9.8a12.5 12.5 0 0 1 17 0M6.7 13.3a8 8 0 0 1 10.6 0', 'C:12,17.6,1.8']),
    'nearby': ('b', ['C:6.8,12,2.2', 'M11.3 7.6a6.3 6.3 0 0 1 0 8.8M15 4.8a10.5 10.5 0 0 1 0 14.4']),
    'sound': ('c', ['M4 9.5v5h3.5l4.5 4v-13l-4.5 4z', 'M15 9a4.2 4.2 0 0 1 0 6M17.7 6.3a8 8 0 0 1 0 11.4']),
    'display': ('b', ['r:3,4.5,18,12,2.2', 'M12 16.5V20M8 20h8']),
    'keyboard': ('w', ['r:2.5,6.5,19,11,2.4', 'C:6.3,10.2,1', 'C:10.1,10.2,1', 'C:13.9,10.2,1', 'C:17.7,10.2,1', 'M8 14h8']),
    'mouse': ('w', ['r:7,3.5,10,17,5', 'M12 7v3.5']),
    'tablet': ('w', ['r:3,5,18,14,2.6', 'M8 15.5l.7-2.7 5.3-5.3 2 2-5.3 5.3z']),
    'gesture': ('c', ['c:12,14,3', 'M6 14a6 6 0 0 1 12 0M12 3.5v4M9.8 5.5L12 3.3l2.2 2.2']),
    'user': ('b', ['c:12,8,3.9', 'M4.5 20a7.5 7.5 0 0 1 15 0']),
    'users': ('b', ['c:9,8.5,3.4', 'M3 19.5a6 6 0 0 1 12 0', 'M15.5 5.4a3.3 3.3 0 0 1 0 6.2M17.6 14.3a6 6 0 0 1 3.4 5.2']),
    'battery': ('g', ['r:2.8,7.5,16,9,2.3', 'M21.5 11v2', 'R:5.6,10.2,7.4,3.6,.8']),
    'clock': ('c', ['c:12,12,8.5', 'M12 7v5l3.5 2']),
    'font': ('w', ['M5 19.5L11.3 5h1.4L19 19.5M7.4 14.2h9.2']),
    'roller': ('p', ['r:3.8,4,13,5.2,1.5', 'M16.8 6.6H20V12h-8v2.6', 'R:10.4,14.6,3.2,6,1']),
    'wallpaper': ('p', ['r:3,4,18,13,2.3', 'M3.5 14l4.5-4 4 3.5 3-2.5 5.5 4.5', 'M8.5 20.5h7']),
    'sparkle': ('p', ['f:M10 4l1.9 5.1L17 11l-5.1 1.9L10 18l-1.9-5.1L3 11l5.1-1.9z', 'f:M18 14l1 2.7 2.7 1-2.7 1-1 2.7-1-2.7-2.7-1 2.7-1z']),
    'blocks': ('g', ['r:4,4,7,7,1.6', 'r:4,13,7,7,1.6', 'r:13,13,7,7,1.6', 'M16.5 4v7M13 7.5h7']),
    'applet': ('g', ['r:3,5,18,14,2.3', 'M3 14.8h18', 'C:17.6,16.9,.9', 'C:14.6,16.9,.9']),
    'desklet': ('g', ['r:3,4,18,16,2.3', 'R:12,7.3,6,5,1', 'M6.5 8h2.6M6.5 11.5h2.6']),
    'panel': ('c', ['r:3,4,18,16,2.3', 'R:3,15,18,5,2', 'M7 8.5h4']),
    'desktop': ('c', ['r:3,4.5,18,12.5,2.2', 'M8.5 20.5h7', 'R:6,7.5,2.8,2.8,.7', 'R:6,11.6,2.8,2.8,.7']),
    'bell': ('y', ['M6 16.3V11a6 6 0 0 1 12 0v5.3l1.5 1.7h-15z', 'M10 20.8h4']),
    'privacy': ('r', ['M3 12s3.2-6 9-6 9 6 9 6-3.2 6-9 6-9-6-9-6z', 'c:12,12,2.7', 'M5 19.5l14-15']),
    'lock': ('y', ['r:5,10.5,14,10,2.3', 'M8 10.5V8a4 4 0 0 1 8 0v2.5', 'C:12,15.5,1.5']),
    'key': ('y', ['c:8,15.7,4.2', 'M11.1 12.7L19.5 4.3M16 7.8l3 3']),
    'moon': ('y', ['t:M19.8 14.3A8.2 8.2 0 1 1 9.7 4.2a6.7 6.7 0 0 0 10.1 10.1z', 'M19.8 14.3A8.2 8.2 0 1 1 9.7 4.2a6.7 6.7 0 0 0 10.1 10.1z']),
    'bolt': ('y', ['t:M13 3L5.5 13.5H11L10 21l8-11h-5.6z', 'M13 3L5.5 13.5H11L10 21l8-11h-5.6z']),
    'onoff': ('r', ['M12 3.5v8', 'M7.2 6.4a7.8 7.8 0 1 0 9.6 0']),
    'windows': ('c', ['r:3,4.5,12.5,10.5,1.9', 'M3 8.3h12.5', 'M9 15v2.7a1.8 1.8 0 0 0 1.8 1.8h8.4a1.8 1.8 0 0 0 1.8-1.8v-6.4a1.8 1.8 0 0 0-1.8-1.8h-3.7']),
    'spaces': ('c', ['R:3.5,4.5,7.5,6.5,1.5', 'r:13,4.5,7.5,6.5,1.5', 'r:3.5,13,7.5,6.5,1.5', 'r:13,13,7.5,6.5,1.5']),
    'globe': ('b', ['c:12,12,8.5', 'M3.5 12h17M12 3.5c2.9 2.5 4.2 5.4 4.2 8.5s-1.3 6-4.2 8.5c-2.9-2.5-4.2-5.4-4.2-8.5s1.3-6 4.2-8.5z']),
    'typing': ('w', ['r:3,4.5,18,15,2.3', 'M8 15.5L12 8l4 7.5M9.4 13h5.2']),
    'info': ('b', ['c:12,12,8.5', 'M12 11.2v5.3', 'C:12,7.8,1.3']),
    'help': ('b', ['c:12,12,8.5', 'M9.5 9.6a2.6 2.6 0 1 1 3.8 2.3c-.9.5-1.3 1-1.3 2', 'C:12,17,1.2']),
    'chip': ('g', ['r:6.5,6.5,11,11,1.9', 'R:10,10,4,4,.9', 'M9.5 3v3.5M14.5 3v3.5M9.5 17.5V21M14.5 17.5V21M3 9.5h3.5M3 14.5h3.5M17.5 9.5H21M17.5 14.5H21']),
    'shield': ('g', ['t:' + SHIELD, SHIELD, 'M8.7 12l2.4 2.4 4.3-4.6']),
    'restore': ('g', ['M4.6 13.5a7.7 7.7 0 1 0 2.1-7L4 9.2M4 4.5v4.7h4.7', 'M12 8.3v4.2l3 1.8']),
    'note': ('y', ['M6 4h12a1.5 1.5 0 0 1 1.5 1.5V14L14 19.5H6A1.5 1.5 0 0 1 4.5 18V5.5A1.5 1.5 0 0 1 6 4z', 'M19.5 14H15.5A1.5 1.5 0 0 0 14 15.5v4', 'M8 8.5h8M8 12h4.5']),
    'omega': ('w', ['M4.5 19.5h4.7v-2.1a7 7 0 1 1 5.6 0v2.1h4.7']),
    'stick': ('c', ['r:7.5,9,9,11.5,2.2', 'r:9.3,3.5,5.4,5.5,.9', 'M12 13v3.5']),
    'document': ('r', [SHEET, 'M14 3.5V8.5h5', 'M8.5 13h7M8.5 16.5h5']),
    'books': ('y', ['r:3.5,4,4.5,16,1', 'r:8,4,4.5,16,1', 'M14 5.6l3.6-1 3.9 14.7-3.6 1z']),
    'compare': ('c', ['M4 8h14l-3.6-3.6M20 16H6l3.6 3.6']),
    'rename': ('c', ['M4 6.5h12M4 12h7M4 17.5h5', 'M12.5 19.5l.6-2.7 6-6 2.1 2.1-6 6z']),
    'webapp': ('b', ['r:3,4.5,18,15,2.3', 'M3 9.2h18', 'C:6,6.9,.9', 'C:8.8,6.9,.9', 'M10 14.3h4']),
    'mail': ('b', ['r:3,5,18,14,2.3', 'M3.8 7l8.2 6.2L20.2 7']),
    'game': ('r', ['M7.5 7.5h9a5 5 0 0 1 4.9 6l-.7 3.3a2 2 0 0 1-3.5.900L15 15.5H9l-2.2 2.2a2 2 0 0 1-3.5-.9l-.7-3.3a5 5 0 0 1 4.9-6z', 'M8.3 10v3.2M6.7 11.6h3.2', 'C:15.3,12.6,1', 'C:17.7,10.6,1']),
    'briefcase': ('y', ['r:3,7.5,18,12,2.2', 'M8.5 7.5v-2A1.5 1.5 0 0 1 10 4h4a1.5 1.5 0 0 1 1.5 1.5v2M3 12.7h18']),
    'code': ('g', ['M8 7l-5 5 5 5M16 7l5 5-5 5M13.7 5l-3.4 14']),
    'palette': ('p', ['M12 3.5a8.5 8.5 0 0 0 0 17c1.7 0 2.2-1.1 1.7-2.3-.6-1.5.400-2.8 2-2.8h2a2.8 2.8 0 0 0 2.8-2.8C20.5 7.5 16.7 3.5 12 3.5z', 'C:8,11,1.2', 'C:11.3,7.6,1.2', 'C:15.7,9,1.2']),
    'flask': ('g', ['M9.3 3.5h5.4M10.5 3.5v6L5 18.3a1.5 1.5 0 0 0 1.3 2.2h11.4a1.5 1.5 0 0 0 1.3-2.2L13.5 9.5v-6', 'M7.6 15h8.8']),
    'cap': ('b', ['M2.5 9.5L12 5l9.5 4.5L12 14z', 'M6.5 11.7V16c3 2.6 8 2.6 11 0v-4.3']),
    'pencil': ('y', ['M4 20l1-4.2L16 4.8 19.2 8 8.2 19z', 'M13.4 7.4l3.2 3.2']),
    'gear': ('w', ['c:12,12,2.6', 'c:12,12,6.3', 'M12 2.8v2.7M12 18.5v2.7M2.8 12h2.7M18.5 12h2.7M5.5 5.5l1.9 1.9M16.6 16.6l1.9 1.9M5.5 18.5l1.9-1.9M16.6 7.4l1.9-1.9']),
    'grid': ('c', [f'C:{x},{y},1.7' for y in (6, 12, 18) for x in (6, 12, 18)]),
    'person': ('b', ['C:12,5,2', 'M4.5 9.5c5 1.4 10 1.4 15 0M12 10.8v4M12 14.8l-3.5 6M12 14.8l3.5 6']),
    'drop': ('p', ['t:M12 3.5c3.6 4.2 5.9 7.2 5.9 10.4a5.9 5.9 0 0 1-11.8 0c0-3.2 2.3-6.2 5.9-10.4z', 'M12 3.5c3.6 4.2 5.9 7.2 5.9 10.4a5.9 5.9 0 0 1-11.8 0c0-3.2 2.3-6.2 5.9-10.4z']),
    'menu': ('c', ['r:4,3.5,13,17,2.2', 'M7.5 8h6M7.5 12h4M7.5 16h2.5', 'f:M13.5 11.5l8 3.4-3.5 1.3-1.3 3.5z']),
    'star': ('y', ['M12 3.8l2.5 5.2 5.7.800-4.1 4 1 5.7-5.1-2.7-5.1 2.7 1-5.7-4.1-4 5.7-.8z']),
    'servers': ('b', ['r:4,4,16,6.7,1.8', 'r:4,13.3,16,6.7,1.8', 'C:7.7,7.35,1.1', 'C:7.7,16.65,1.1', 'M12 7.35h4.5M12 16.65h4.5']),
    'box': ('y', ['M12 3.5l8 4v9l-8 4-8-4v-9z', 'M4.3 7.7L12 11.5l7.7-3.8M12 11.5v9']),
    'download': ('c', ['M12 4v11M7.5 10.8L12 15.3l4.5-4.5M5 20h14']),
    'home': ('c', ['M3.8 11.5L12 4.5l8.2 7M6 10v9.5h12V10', 'M10 19.5V14.5h4v5']),
    'cloud': ('b', ['M7 18.5a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.4 1.3 3.9 3.9 0 0 1-.4 7.7z']),
    'share': ('b', ['c:6.5,12,2.4', 'c:17,6.5,2.4', 'c:17,17.5,2.4', 'M8.7 10.9l6.2-3.3M8.7 13.1l6.2 3.3']),
    'heart': ('r', ['M12 20C5.5 15.5 3.5 12.3 3.5 9.2A4.3 4.3 0 0 1 12 7.5a4.3 4.3 0 0 1 8.5 1.7C20.5 12.3 18.5 15.5 12 20z']),
    'sync': ('g', ['M5 10a7.5 7.5 0 0 1 13-2.5L20 9.5M20 4.8v4.7h-4.7', 'M19 14a7.5 7.5 0 0 1-13 2.5L4 14.5M4 19.2v-4.7h4.7']),
    'alert': ('y', ['M12 4l9 15.5H3z', 'M12 10v4.5', 'C:12,17,1.1']),
    'scroll': ('c', ['r:4,3.5,16,17,2.3', 'M16.3 7.5v5', 'M7.5 8h5M7.5 12h5M7.5 16h5']),
    'plug': ('y', ['M8.5 3.5v4.5M15.5 3.5v4.5', 'M6 8h12v3a6 6 0 0 1-12 0z', 'M12 17v4']),
}

# What each symbol stands for: icon names used by Mint's own tools, settings pages, menu categories and the usual desktop apps.
NAMES = {
    'files': 'system-file-manager nemo org.gnome.Nautilus org.gnome.Files thunar caja', 'terminal': 'utilities-terminal org.gnome.Terminal gnome-terminal org.gnome.Terminal.Preferences mate-terminal xfce4-terminal org.gnome.Console',
    'settings': 'preferences-system cs-general org.gnome.Settings preferences-desktop cs-cat-prefs gnome-control-center cinnamon-settings', 'calculator': 'accessories-calculator org.gnome.Calculator gnome-calculator mate-calc',
    'editor': 'accessories-text-editor xed org.gnome.gedit org.gnome.TextEditor pluma', 'calendar': 'org.gnome.Calendar gnome-calendar office-calendar', 'store': 'mintinstall system-software-install org.gnome.Software applications-featured',
    'update': 'mintupdate system-software-update software-update-available mintupgrade', 'monitor': 'utilities-system-monitor org.gnome.SystemMonitor gnome-system-monitor mate-system-monitor', 'screenshot': 'applets-screenshooter org.gnome.Screenshot gnome-screenshot',
    'archive': 'file-roller org.gnome.FileRoller engrampa', 'image': 'xviewer pix eog org.gnome.eog org.gnome.Loupe', 'music': 'org.gnome.Rhythmbox3 rhythmbox org.gnome.Music', 'video': 'applications-multimedia xplayer org.gnome.Totem',
    'camera': 'org.gnome.Cheese cheese org.gnome.Snapshot', 'disk': 'org.gnome.DiskUtility gnome-disks', 'usage': 'org.gnome.baobab baobab', 'printer': 'cs-printer', 'scanner': 'org.gnome.SimpleScan simple-scan', 'network': 'cs-network preferences-system-network',
    'nearby': 'cs-bluetooth blueman', 'sound': 'cs-sound multimedia-volume-control', 'display': 'cs-display video-display-settings preferences-desktop-display', 'keyboard': 'cs-keyboard preferences-desktop-keyboard preferences-desktop-keyboard-shortcuts cinnamon-virtual-keyboard onboard org.gnome.Tecla',
    'mouse': 'cs-mouse preferences-desktop-mouse', 'tablet': 'cs-tablet', 'gesture': 'cs-gestures', 'user': 'cs-user', 'users': 'cs-user-accounts system-users mintsysadm-users gnome-online-accounts-gtk', 'battery': 'cs-power org.gnome.PowerStats gnome-power-manager gnome-power-statistics',
    'clock': 'cs-date-time preferences-system-time org.gnome.clocks', 'font': 'cs-fonts org.gnome.font-viewer preferences-desktop-font applications-fonts', 'roller': 'cs-themes preferences-desktop-theme cs-cat-appearance', 'wallpaper': 'cs-backgrounds preferences-desktop-wallpaper',
    'sparkle': 'cs-desktop-effects', 'blocks': 'cs-extensions org.gnome.Shell.Extensions org.gnome.Extensions', 'applet': 'cs-applets', 'desklet': 'cs-desklets', 'panel': 'cs-panel preferences-ubuntu-panel mate-panel', 'desktop': 'cs-desktop mate-desktop', 'bell': 'cs-notifications preferences-system-notifications org.gnome.Evolution-alarm-notify',
    'privacy': 'cs-privacy preferences-system-privacy', 'lock': 'cs-screensaver preferences-desktop-screensaver', 'key': 'org.gnome.seahorse.Application seahorse fingwit', 'moon': 'cs-nightlight', 'bolt': 'cs-startup-programs session-properties', 'onoff': 'cs-login lightdm-settings',
    'windows': 'cs-windows preferences-system-windows', 'spaces': 'cs-workspaces cs-overview', 'globe': 'applications-internet cs-language preferences-desktop-locale applications-webbrowsers', 'typing': 'cs-input-method mintlocale-im ibus ibus-setup preferences-desktop-input-method', 'info': 'mintreport cs-info',
    'help': 'org.gnome.Yelp help-browser yelp', 'chip': 'cs-drivers mintdrivers cs-cat-hardware preferences-desktop-peripherals', 'shield': 'cs-firewall gufw preferences-system-firewall', 'restore': 'timeshift mintbackup deja-dup', 'note': 'sticky', 'omega': 'accessories-character-map gucharmap org.gnome.Characters gnome-characters',
    'stick': 'mintstick', 'document': 'xreader org.gnome.Evince evince org.gnome.Papers', 'books': 'thingy', 'compare': 'org.gnome.Meld', 'rename': 'bulky', 'webapp': 'webapp-manager applications-webapps', 'game': 'applications-games', 'briefcase': 'applications-office', 'code': 'applications-development mint-dev-settings org.gnome.Devhelp',
    'palette': 'applications-graphics', 'flask': 'applications-science', 'cap': 'applications-education', 'pencil': 'applications-accessories', 'gear': 'applications-system mintsysadm mintsysadm-settings-user cs-cat-admin applications-utilities ca.desrt.dconf-editor', 'grid': 'applications-other applications-all alacarte cs-category-view',
    'person': 'cs-universal-access preferences-desktop-accessibility', 'drop': 'cs-color preferences-color', 'menu': 'cs-actions', 'star': 'mintwelcome cs-default-applications', 'servers': 'mintsources cs-sources software-properties-mint software-properties', 'scroll': 'cs-scrollbar-style', 'plug': 'cs-thunderbolt',
    'mail': 'internet-mail', 'heart': 'applications-chat',
}
NAMES = {g: n.split() for g, n in NAMES.items()}

# Folders: the symbol on the front, and the folder names it is for. Folders named after a company or product get a plain meaning, never a logo.
FOLDERS = {
    '': 'folder folder-open folder_open folder-drag-accept folder-visiting inode-directory gtk-directory stock_folder stock_open folder-linux folder-gnome folder-kde folder-apple folder-android',
    'home': 'user-home user-home-open folder-home folder_home folder_home2 gnome-home', 'desktop': 'user-desktop desktop folder-desktop', 'document': 'folder-documents folder-documents-open folder-text folder-txt folder_wordprocessing folder-notes folder-obsidian',
    'download': 'folder-download folder-downloads folder-download-open', 'music': 'folder-music folder-music-open folder-sound library-music', 'image': 'folder-pictures folder-pictures-open folder-picture folder-image folder-images folder-photo folder-photos folder-image-people',
    'video': 'folder-video folder-videos folder-videos-open', 'camera': 'folder-camera folder-videocamera', 'pencil': 'folder-templates folder-templates-open', 'share': 'folder-public folder-publicshare folder-publicshare-open',
    'network': 'folder-remote folder-remote-open folder-network network repository gtk-network knetattach', 'cloud': 'folder-cloud folder-dropbox folder-gdrive folder-google-drive folder-mega folder-meocloud folder-nextcloud folder-onedrive folder-owncloud folder-pcloud folder-yandex-disk insync-folder',
    'code': 'folder-code folder-development folder-script folder-git folder-github folder-gitlab folder-html folder-java folder-projects', 'game': 'folder-games folder-steam', 'archive': 'folder-tar folder-backup', 'lock': 'folder-locked folder-encrypted folder-private certificate-server', 'key': 'folder-unlocked folder-decrypted',
    'star': 'folder-favorites', 'clock': 'folder-recent folder-temp', 'mail': 'folder-mail folder-mail-cloud', 'printer': 'folder-print', 'books': 'folder-books', 'help': 'folder_man', 'alert': 'folder-important', 'sync': 'folder-sync folder-syncthing folder-torrent', 'wifi': 'folder-wifi',
    'windows': 'folder-vbox folder-vmware folder-wine', 'chip': 'folder-arduino', 'gear': 'folder-systemd', 'box': 'folder-docker folder-snap', 'grid': 'folder-applications', 'monitor': 'folder-activities', 'disk': 'folder-cd',
}
FOLDERS = {g: n.split() for g, n in FOLDERS.items()}


def shapes(items, colour, width=1.7, tint=.22):
    """The symbol as SVG elements on the 24 x 24 grid."""
    out = []
    line = f'fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'
    for i in items:
        kind, _, v = i.partition(':') if i[1] == ':' else ('', '', i)
        if kind in ('', 'f', 't'):
            style = {'': line, 'f': f'fill="{colour}"', 't': f'fill="{colour}" fill-opacity="{tint}"'}[kind]
            out.append(f'<path d="{v}" {style}/>')
            continue
        n = v.split(',')
        if kind in 'cC':
            out.append(f'<circle cx="{n[0]}" cy="{n[1]}" r="{n[2]}" ' + (line if kind == 'c' else f'fill="{colour}"') + '/>')
        else:
            out.append(f'<rect x="{n[0]}" y="{n[1]}" width="{n[2]}" height="{n[3]}" rx="{n[4]}" ' + (line if kind == 'r' else f'fill="{colour}"') + '/>')
    return ''.join(out)
