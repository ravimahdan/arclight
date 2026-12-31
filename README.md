# Arclight

A calm theme for **Linux Mint Cinnamon**, dark or light, with a quiet instrument-panel feel: soft surfaces, thin lit edges and one accent colour. The same look everywhere, from the login screen to your apps, and easy on the eyes for long sessions.

![Arclight desktop](previews/desktop.png)

![Arclight Light desktop](previews/desktop-light.png)

## Six accents, dark and light

![All twelve looks](previews/looks.png)

| Command | Accent |
|---|---|
| `arclight accent arc` | Cyan (the default) |
| `arclight accent ember` | Amber, warm for late hours |
| `arclight accent fern` | Green |
| `arclight accent iris` | Violet |
| `arclight accent rose` | Pink |
| `arclight accent cobalt` | Blue |

`arclight mode light` and `arclight mode dark` switch between light and dark and keep your accent. `arclight mode auto` does it by the clock: light from 07:00 to 19:00, dark otherwise. For your own times, use for example `arclight mode auto 06:30 18:00`. It's off until you turn it on, and choosing light or dark yourself turns it off again. Apps, icons, terminal, code editors and wallpaper all follow. The login screen stays dark cyan.

![Arclight Ember desktop](previews/desktop-ember.png)

## What it covers

| Area | Themed |
|---|---|
| Desktop | Panel, menu, calendar, notifications, window frames, wallpaper |
| Apps | GTK 3, GTK 4 and libadwaita, Qt 5 and Qt 6, KDE apps, Flatpaks |
| Tools | GNOME Terminal, VS Code and VSCodium |
| Icons and pointer | Its own folders, app symbols and mouse pointer, and matching icons for every app you install |
| Startup | Login screen |

![Buttons, lists and switches in GTK, libadwaita and Qt](previews/controls.png)

## Three icon styles

![The three icon styles](previews/icon-styles.png)

| Command | Style |
|---|---|
| `arclight icons lit` | Each app's symbol in its own colour, on a quiet tile (the default) |
| `arclight icons one` | Every symbol in your accent colour |
| `arclight icons full` | Tiles in each app's full colours |
| `arclight icons plain` | No tiles: Papirus icons and the original logos |

The symbols for system tools, settings and folders are Arclight's own drawings. Icons for your other apps are made on your computer from the apps' own logos, so every app matches, including ones you install later.

![Mouse pointers](previews/pointers.png)

## Install

```bash
git clone https://github.com/ravimahdan/arclight.git
cd arclight
./install.sh
```

Then log out and back in. It saves your current look first, so you can always go back.

| Command | What it does |
|---|---|
| `./install.sh` | Everything; asks for your password |
| `./install.sh --user` | Your account only, no password needed |
| `./install.sh --uninstall` | Removes it all and restores your previous look |

> **Had an earlier version?** Arclight no longer changes the boot menu or splash. `sudo ./system.sh remove-boot` puts back the ones you had before.

**Made for** Linux Mint 27 with Cinnamon 6.6 on X11, the only system it has been tested on. Other Mint versions may work but are untested. Installing needs `papirus-icon-theme`, `qt5ct` and `qt6ct`; `./install.sh` adds whichever are missing, `--user` does not.

## Use

If `arclight` isn't found, log out and back in once.

| Command | What it does |
|---|---|
| `arclight accent ember` | Accent: `arc`, `ember`, `fern`, `iris`, `rose` or `cobalt` |
| `arclight mode light` | Light look; `arclight mode dark` goes back |
| `arclight mode auto` | Light by day, dark by night (off by default) |
| `arclight comfort on` | Slightly warmer screen from sunset to sunrise (off by default) |
| `arclight breaks on` | A gentle reminder to rest your eyes every 20 minutes |
| `arclight icons lit` | Icon style: `lit`, `one`, `full` or `plain` |
| `arclight icons` | Makes icons for apps you just installed; also runs at every login |
| `arclight status` | Checks that every part still matches |
| `arclight repair` | Puts every part back in step |
| `arclight undo` | Restores the look you had before (your account only) |

## Good to know

- **Some web apps keep their old icon.** Shortcuts that point to a picture file, as web apps do, can't be themed.
- **An app still shows the old pointer?** Close and reopen it. Some apps, such as VLC, load the pointer once when they start.
- **Changed your pointer size?** Run `arclight repair`, or log out and back in, so every app follows it.
- **Your own changes survive an undo.** Settings other programs saved while Arclight was on are kept, and so are terminal profiles you made. A wallpaper you pick yourself stays when you switch accent or repair.
- **Text contrast is checked.** The build stops if any text falls outside a comfortable range.

## Build and test

`dist/` is ready to install. Rebuild it after changing colours in `src/palette.py` or after a Mint theme update:

```bash
python3 src/build_all.py
```

It lists any missing packages. To check your changes:

```bash
tests/run_all.sh
```

This takes about a minute and changes nothing on your system: it uses throwaway accounts and sandboxes. Add `--desktop` to also open real apps in hidden test desktops. It needs `bubblewrap`, `xvfb`, `xdotool` and `wmctrl`.

## More for Cinnamon

- [Arc Deck](https://github.com/ravimahdan/arc-deck): a start menu that shows all your apps at once
- [System Dashboard](https://github.com/ravimahdan/system-dashboard): CPU, GPU, memory, network and drives on the desktop
- [TODO Plus](https://github.com/ravimahdan/todo-plus): a task list on the desktop, with reminders and undo
- [Per-monitor brightness](https://github.com/ravimahdan/per-monitor-brightness): a brightness slider for each monitor

## Credits and licence

Arclight is free software under the [GNU GPL, version 3](LICENSE) or later. Its themes are based on Linux Mint's Mint-Y and its pointers on Bibata; both are free software. [CREDITS.md](CREDITS.md) lists every source, its authors and what was changed.

No app or company logos are included. This is an independent project, not affiliated with Linux Mint.
