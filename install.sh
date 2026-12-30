#!/bin/bash
# bash install.sh : run it in Omalauncher's own terminal. Copies the pages and their helpers; what was there is kept as .bak
set -e; cd "$(dirname "$0")"
W=~/.config/omalauncher/widgets; B=~/.local/bin
mkdir -p "$W" "$B" ~/.config/tmux ~/.cache/city ~/.local/share/city ~/.local/share/films
[ -e ~/.config/tmux/tmux.conf ] || touch ~/.config/tmux/tmux.conf
put() { [ -e "$2" ] && ! cmp -s "$1" "$2" && cp -p "$2" "$2.bak"; cp "$1" "$2"; }
for f in manga boulevard eyes; do put "widgets/$f.owl" "$W/$f.owl"; done
for f in city steps-listen wake; do put "bin/$f" "$B/$f"; chmod 755 "$B/$f"; done
for c in luajit perl tmux; do command -v $c >/dev/null || echo "missing: $c (pacman -S $c)"; done
if [ -f map/map.bin ]; then cp map/map.bin ~/.local/share/city/map.bin; fi
if [ -f ~/.local/share/city/map.bin ]; then luajit "$B/city" here again; else echo "no map yet: see map/README.md"; fi
command -v owl-check >/dev/null && for f in manga boulevard eyes; do owl-check "$W/$f.owl"; done
echo "copied. Now put the pages on your home: see README.md"
