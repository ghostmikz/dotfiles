# dotfiles

My Fedora 44 + SwayFX setup. It has two themes, and one command changes everything at once: bar, menus, wallpaper, notifications, terminal, lock screen and login screen.

- **persona**: Persona 3 Reload. Moving train wallpaper with a music player, tarot card theme picker, calendar.
- **minecraft**: the bar is the in-game HUD, the app menu is the creative inventory, the power menu is the Game Menu.

## Screenshots

### Persona

![Persona desktop](screenshots/persona-desktop.jpg)

| | |
| --- | --- |
| ![Terminal](screenshots/persona-terminal.jpg) | ![App menu](screenshots/persona-menu.jpg) |
| ![Theme picker](screenshots/persona-themes.jpg) | ![System menu](screenshots/persona-power.jpg) |

### Minecraft

![Minecraft desktop](screenshots/minecraft-desktop.jpg)

| | |
| --- | --- |
| ![Terminal](screenshots/minecraft-terminal.jpg) | ![App menu](screenshots/minecraft-menu.jpg) |
| ![Theme picker](screenshots/minecraft-themes.jpg) | ![Game Menu](screenshots/minecraft-power.jpg) |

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
- Fonts: Archivo, Anton, JetBrains Mono, Craft Pixel
