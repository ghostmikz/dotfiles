#!/bin/bash
# Copies these dotfiles into your home folder. Anything it replaces is saved first.
#   ./install.sh            configs only
#   ./install.sh --login    also the login screen (asks for sudo)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
backup="$HOME/dotfiles-backup-$(date +%F-%H%M%S)"

cd "$here/home"
find . -type f -print0 | while IFS= read -r -d '' f; do
    f=${f#./}
    if [ -e "$HOME/$f" ] && ! cmp -s "$f" "$HOME/$f"; then
        mkdir -p "$backup/$(dirname "$f")"; cp -a "$HOME/$f" "$backup/$f"
    fi
    mkdir -p "$HOME/$(dirname "$f")"; cp -a "$f" "$HOME/$f"
done
# a few programs need full paths
for f in .config/sway/config.d/90-bar.conf .config/waypaper/config.ini .local/share/dbus-1/services/org.freedesktop.Notifications.service .zshrc; do
    sed -i "s|/home/ghostmikz|$HOME|g" "$HOME/$f"
done
command -v fc-cache >/dev/null && fc-cache -f || true

if [ "${1:-}" = --login ]; then
    t=/usr/share/sddm/themes/ghostmikz
    sudo mkdir -p "$t" /etc/sddm.conf.d
    sudo cp "$here"/system/sddm-theme/* "$t/"
    sudo chown "$USER" "$t"/{background.jpg,blurred.jpg,theme.conf}   # so the theme command can recolor it
    sudo cp "$here/system/sddm.conf" /etc/sddm.conf.d/10-ghostmikz.conf
fi

[ -d "$backup" ] && echo "Your old files are in $backup"
echo "Done. Start Sway, then run: systemctl --user enable --now theme-toasts; theme set persona3"
