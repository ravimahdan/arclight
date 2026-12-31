# Credits and licences

Arclight as a whole is free software under the GNU General Public License, version 3 or (at your option) any later version. See [LICENSE](LICENSE).

## Made for Arclight

The folder icons, all app symbols and tiles, the wallpapers, the colours, the terminal and editor themes and all scripts were made for this project. The symbols are drawn in [src/glyphs.py](src/glyphs.py) and are not taken from any other icon set.

## Changed from other free software

| Part | Source | Copyright | Licence | What was changed |
|---|---|---|---|---|
| Window, app and desktop themes (`dist/themes`) | [Mint-Y and Mint-Y-Dark, from mint-themes](https://github.com/linuxmint/mint-themes) | 2012-2014 Clement Lefebvre and the Linux Mint team | GPL-3+ | New colours and extra styles; December 2026 |
| Mouse pointers (`dist/icons/*/cursors`) | Bibata Modern Ice, as shipped in Linux Mint's mint-cursor-themes | 2012-2018 Linux Mint; Bibata by Abdulkaiz Khatri | GPL-3+ | New colours; December 2026 |

The source of every changed file is in this repository: run `python3 src/build_all.py` to make `dist/` again.

## Used, but not included

- **Papirus icons** (Papirus Development Team, GPL-3) come from your system's own `papirus-icon-theme` package.
- **App logos** are never included. On your computer, `arclight icons` reads the logos of the apps you have installed and makes matching icons from them, for your account only.

## Names and trademarks

Names and logos of apps and companies belong to their owners. File names such as `folder-dropbox` only tell the desktop which folder a picture is for; the picture is a plain symbol. Arclight is an independent project and is not affiliated with or endorsed by Linux Mint or any app or company named here.
