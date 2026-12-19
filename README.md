# Keychron K1 RGB for macOS

[![macOS tests](https://github.com/pipegoods/keychron-k1-rgb/actions/workflows/ci.yml/badge.svg)](https://github.com/pipegoods/keychron-k1-rgb/actions/workflows/ci.yml)

Set the color, brightness and built-in lighting effects of a **wired Keychron K1 RGB** from Terminal or a [SwiftBar](https://github.com/swiftbar/SwiftBar) menu. The interface is in Spanish. [Instrucciones en español](README.es.md) · [Effect guide](src/GUIA.txt)

> Experimental, independent project. Sends USB HID reports to the keyboard’s LED storage. Changes can persist. Back up first and keep the keyboard connected during writes. This tool does not flash firmware.

## Check your keyboard

Tested on one Apple Silicon Mac and one K1 RGB over USB. The helper requires exactly one matching interface.

| Property | Required value |
| --- | --- |
| Product | `K1-Keyboard` |
| Vendor / product | `05ac:024f` |
| IOHID VersionNumber | `278` (0x0116) |
| Primary usage / feature report size | 6 / 64 bytes |
| LED layout | 18 pages of 64 bytes, checked at initialization |

The USB IDs are shared with other models. Bluetooth, white-only keyboards, K1 Pro, Max, QMK variants and per-key painting are outside the tested scope. If initialization refuses your layout, please [report the revision](https://github.com/pipegoods/keychron-k1-rgb/issues) instead of removing the checks.

## Install from source

Use macOS with Apple Command Line Tools (`xcode-select --install` if missing), Git and Python 3.9+ on PATH. No sudo, third-party Python packages or background server required.

```sh
git clone https://github.com/pipegoods/keychron-k1-rgb.git
cd keychron-k1-rgb
./install.sh
export PATH="$HOME/.local/bin:$PATH"
k1-rgb init
k1-rgb status
```

Initialization reads the LED area twice and saves a local baseline only when both reads agree. It never overwrites an existing baseline. Keep this backup with the same physical keyboard. Use one keyboard per installation. For repeated use add the PATH line to your shell profile.

**Permissions.** If macOS denies HID access, check Privacy & Security → Input Monitoring for the application invoking the helper. That permission can expose keyboard input to the entire host app and its plugins. Only grant it to trusted hosts. The helper does not register keyboard event callbacks. No Full Disk Access is required.

**Karabiner-Elements users.** If the keyboard is busy, close Karabiner or run `k1-rgb --karabiner init` to opt in persistently. During exclusive access the tool backs up the current JSON, temporarily ignores this K1 in the selected profile, then restores the file unless it changed externally. Avoid concurrent edits. See [recovery](#recovery) before enabling this option.

## Examples

```sh
k1-rgb color red
k1-rgb color '#00ff00'
k1-rgb brightness 80
k1-rgb effect 7 ff0000 0 15 7 0
k1-rgb undo
```

The effect arguments are mode, RGB hex, multicolor (0 or 1), brightness (0–15), speed (0–15), direction. The example selects breathing red. Use 0 for direction unless specified below. Brightness 0 turns off the light. Use a fixed color before adjusting brightness from an untouched backup.

| IDs in order | Effects |
| --- | --- |
| 1–5 | Solid, key light-up, key dim, sparkle, rain |
| 6–10 | Random colors, breathing, spectrum cycle, rings, vertical gradient |
| 11–15 | Rainbow wave, edges, horizontal key lines, diagonal key lines, ripples |
| 16–19 | Sequence, wave, diagonal lines, back and forth |

Modes 6 and 8 require multicolor. Mode 10 accepts up (2) or down (3). Modes 11, 16 and 19 accept left (0) or right (1). Solid red, solid green and red breathing were visually confirmed. Other combinations are experimental. USB readback verifies bytes only. Physical lighting keys can change what you see independently.

## Optional menu bar

Install SwiftBar, select a plugin folder in its preferences, then run the installer again with that existing folder as its argument. For example, if you chose `~/SwiftBar`:

```sh
./install.sh "$HOME/SwiftBar"
```

Look for the keyboard icon. **Color** opens presets and a macOS picker. **Brillo** controls brightness. **Velocidad** and **Dirección** appear for supported effects. **Deshacer** restores the previous write. Refreshes use cached data. Choose **Leer memoria USB** to query the keyboard.

## Recovery

- `k1-rgb undo` swaps the last two states. `k1-rgb restore` writes your initial LED backup. If dark, try F6 or Fn + the lighting key. [Keychron shortcuts](https://www.keychron.com/blogs/news/k1-key-combinations)
- Retry a flaky read with `K1_SLOW=1 k1-rgb status`. If validation fails, stop writing and report the error. Never import someone else’s backup.
- State lives in `~/.local/share/k1-rgb`. After a forced interruption, compare `karabiner-before.json` there with `~/.config/karabiner/karabiner.json` before recovering any changes. Delete the local `karabiner-opt-in` marker to opt out.
- To update, pull the new source and rerun the same installer. To uninstall, remove the installed `k1rgb.1m.sh` from SwiftBar and the `~/.local/bin/k1-rgb` symlink. Keep the state directory until you have secured the backup. Revoke unused permissions.

## Development

Run `./tests/run.sh` to build the native helper and test the CLI and menu against simulated storage in a temporary home. No physical keyboard is used in CI. See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).

Released under [GPL-2.0-or-later](LICENSE). Protocol research and effect mapping draw on [OpenRGB’s Keychron controller](https://github.com/CalcProgrammer1/OpenRGB/tree/master/Controllers/KeychronKeyboardController), including work by Morgan Guimard. This project is unaffiliated with Keychron, OpenRGB or SwiftBar.
