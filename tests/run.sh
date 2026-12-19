#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/plugins"
export HOME="$tmp"
./install.sh "$tmp/plugins"
cd "$tmp/.local/share/k1-rgb"
mv hid hid-native
cat > hid <<'PY'
#!/usr/bin/env python3
import sys
from pathlib import Path
device=Path("mock.bin")
if sys.argv[1]=="write":
    device.write_bytes(sys.stdin.buffer.read())
else:
    sys.stdout.buffer.write(device.read_bytes())
PY
chmod +x hid
cli="$tmp/.local/bin/k1-rgb"
menu="$tmp/plugins/k1rgb.1m.sh"
python3 -c 'import menu; menu.bluetooth_menu=lambda:False; menu.menu()' | grep 'init'
if "$cli" color red; then exit 1; fi
dd if=/dev/zero of=mock.bin bs=1152 count=1 2>/dev/null
if "$cli" init; then exit 1; fi
test ! -e baseline.bin
python3 - <<'PY'
from pathlib import Path
data=bytearray(1152)
for i,mode in enumerate([1,2,3,4,5,6,7,128]+[0]*9+[5]):
    if mode:
        data[i*64]=mode
        data[i*64+62:i*64+64]=b'\xaa\x55'
Path("mock.bin").write_bytes(data)
PY
"$cli" init
cp baseline.bin reference.bin
for action in "color green" "brightness 5" "effect 9 ff0000 1 15 15 0" "undo"; do
    if "$cli" $action; then exit 1; fi
    cmp mock.bin reference.bin
done
if "$menu" mode 7; then exit 1; fi
cmp mock.bin reference.bin
"$cli" status
python3 - <<'PYTHON'
import runpy
from pathlib import Path
k = runpy.run_path("keychron")
base = Path("reference.bin").read_bytes()
bad = k["effect"](base, 9, bytes.fromhex("ff0000"), True, 15, 15, 0)
assert base[128] == 3 and bad[128] == 9
Path("mock.bin").write_bytes(bad)
PYTHON
"$cli" restore
cmp mock.bin reference.bin
cp "$OLDPWD"/tests/test*.py .
python3 test.py
python3 test_menu.py
