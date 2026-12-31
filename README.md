# dotfiles

My Fedora 44 + SwayFX setup. It has three themes, and one command changes everything at once: bar, menus, wallpaper, notifications, terminal, lock screen and login screen.

- **persona3**: Persona 3 Reload. Moving train wallpaper with a music player, moving menu pages, tarot card theme picker, calendar. The bar shows battery as HP and volume as SP.
- **persona5**: Persona 5. Moving Joker menu, cut-out lettering, day change calendar, and notifications as text messages.
- **minecraft**: the bar is the in-game HUD, the app menu is the creative inventory, the power menu is the Game Menu.

## Screenshots

### Persona 3

![Desktop](screenshots/persona3-desktop.jpg)

| | |
| --- | --- |
| ![Terminal, cava and cmatrix](screenshots/persona3-terminal.jpg)<br>Terminal, cava and cmatrix | ![Menu](screenshots/persona3-menu.jpg)<br>Menu |
| ![Apps](screenshots/persona3-apps.jpg)<br>Apps | ![Stats](screenshots/persona3-stats.jpg)<br>Stats |
| ![System](screenshots/persona3-power.jpg)<br>System | ![Theme changer](screenshots/persona3-themes.jpg)<br>Theme changer |

![Calendar](screenshots/persona3-calendar.jpg)

### Persona 5

![Desktop](screenshots/persona5-desktop.jpg)

| | |
| --- | --- |
| ![Terminal, cava and cmatrix](screenshots/persona5-terminal.jpg)<br>Terminal, cava and cmatrix | ![Menu](screenshots/persona5-menu.jpg)<br>Menu |
| ![Apps](screenshots/persona5-apps.jpg)<br>Apps | ![Stats](screenshots/persona5-stats.jpg)<br>Stats |
| ![System](screenshots/persona5-power.jpg)<br>System | ![Theme changer](screenshots/persona5-themes.jpg)<br>Theme changer |

![Calendar](screenshots/persona5-calendar.jpg)

### Minecraft

![Desktop](screenshots/minecraft-desktop.jpg)

| | |
| --- | --- |
| ![Terminal, cava and cmatrix](screenshots/minecraft-terminal.jpg)<br>Terminal, cava and cmatrix | ![App menu](screenshots/minecraft-menu.jpg)<br>App menu |
| ![Game Menu](screenshots/minecraft-power.jpg)<br>Game Menu | ![Theme changer](screenshots/minecraft-themes.jpg)<br>Theme changer |

## Keys

| Key | What it does |
| --- | --- |
| Super+T | pick a theme |
| Super+D | app menu |
| Super+Escape | lock, sleep, log out, restart, shut down |

## Install

Made for Fedora with a 1920x1200 screen. Other setups will need changes.

```sh
sudo dnf copr enable swayfx/swayfx
sudo dnf install --allowerasing swayfx swaybg swayidle swaylock kitty rofi waybar fastfetch ImageMagick \
    gtk-layer-shell python3-gobject python3-cairo playerctl brightnessctl grimshot papirus-icon-theme
git clone https://github.com/ghostmikz/dotfiles ~/dotfiles
~/dotfiles/install.sh            # add --login for the login screen too (needs sddm)
```

It also uses `waypaper` to restore the wallpaper at login. I got that from the `solopasha/hyprland` copr.

Files it replaces are saved in `~/dotfiles-backup-<date>`. The shell config expects oh-my-zsh and powerlevel10k.

### Missing pictures

The newer Persona pictures and videos are game art, so they are not in this repo. Without them the Persona 3 bar and the Persona 5 theme do not work. You need your own files in:

- `~/.config/themes/_layouts/persona/img/game`
- `~/.config/themes/_layouts/persona5/img`
- `~/.config/themes/persona3` (`menu-apps`, `menu-stats` and `menu-system`, each as `.mp4` and `.png`)
- `~/.config/themes/persona5` (`wallpaper.png` and `logo.png`)

## The theme command

```sh
theme                    # pick a theme
theme set NAME
theme add NAME IMAGE     # make a theme from a wallpaper
theme edit NAME
```

Themes are in `~/.config/themes/<name>`, and the bars and menus are in `~/.config/themes/_layouts`. The configs for kitty colors, rofi, waybar, fastfetch and swaylock are written by the command, so edit the theme instead of those files.

## Credits

- Train wallpaper idea and art: [Persona-Quickshell](https://github.com/Yujonpradhananga/Persona-Quickshell)
- Persona art belongs to ATLUS and SEGA. Minecraft textures belong to Mojang. This is a fan project and isn't connected to either.
- The Persona 3 menu and bar were matched against the fan-made [p3r-reload-menu](https://github.com/AtelierMizumi/p3r-reload-menu)
- Fonts: Archivo, Anton, JetBrains Mono, Craft Pixel
