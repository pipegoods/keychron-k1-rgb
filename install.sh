#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")"
dir="$HOME/.local/share/k1-rgb"
bin="$HOME/.local/bin"
cmd="$bin/k1-rgb"
if [ "$#" -gt 1 ]; then echo "Usage: ./install.sh [SwiftBar-plugin-directory]" >&2; exit 2; fi
if [ "$#" -eq 1 ]; then
    plugins=$(cd "$1" && pwd)
    plugin="$plugins/k1rgb.1m.sh"
    if [ -e "$plugin" ] && ! cmp -s src/launcher "$plugin"; then echo "Plugin already exists" >&2; exit 1; fi
fi
if [ -e "$cmd" ] && [ "$(readlink "$cmd" || true)" != "$dir/cli" ]; then echo "Command already exists" >&2; exit 1; fi
python=$(python3 -c 'import sys; assert sys.version_info >= (3,9); print(sys.executable)')
mkdir -p "$dir" "$bin"
clang -Wall -Wextra -Werror -O2 src/hid.c -framework IOKit -framework CoreFoundation -o "$dir/hid.new"
mv "$dir/hid.new" "$dir/hid"
for f in keychron effects.py menu.py GUIA.txt launcher cli; do cp "src/$f" "$dir/$f"; done
printf '%s\n' "$python" > "$dir/python-path"
chmod 700 "$dir/cli" "$dir/launcher"
ln -sfn "$dir/cli" "$cmd"
if [ "$#" -eq 1 ]; then install -m 700 src/launcher "$plugin"; fi
echo "Installed. Connect one compatible keyboard, then run $cmd init"
