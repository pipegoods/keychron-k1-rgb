# Keychron RGB diagnostics for macOS

> [!WARNING]
> **Stop using v0.1.0.** [Upgrade and recovery](#recovery). The tested keyboard reports K1-Keyboard over USB and Keychron K4 over Bluetooth. After effect writes it stopped responding on mode changes. Restoring the original LED backup and powering off for 10 seconds recovered typing and pairing. Avoid effect writes on this model pending investigation.

[![macOS tests](https://github.com/pipegoods/keychron-k1-rgb/actions/workflows/ci.yml/badge.svg)](https://github.com/pipegoods/keychron-k1-rgb/actions/workflows/ci.yml)

SwiftBar shows the connection and physical lighting shortcuts. USB supports backup, inspection and recovery. Color, brightness, effect and undo commands are blocked before opening HID. [Instrucciones en español](README.es.md) · [K4 findings](K4.md)

> Experimental, independent project. Sends USB HID reports to the keyboard’s LED storage. Changes can persist. Back up first and keep the keyboard connected during writes. This tool does not flash firmware.

## Check your keyboard

Tested on one Apple Silicon Mac with a K4 identifying as K1-Keyboard over USB. The helper requires exactly one matching interface.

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

## Optional menu bar

Install SwiftBar, select a plugin folder in its preferences, then run the installer again with that existing folder as its argument. For example, if you chose `~/SwiftBar`:

```sh
./install.sh "$HOME/SwiftBar"
```

Open the keyboard icon to check the connection. USB readings are cached until manually refreshed.

## Recovery

1. Stop using the old CLI and menu. Keep your original `~/.local/share/k1-rgb/baseline.bin`. Updating Git alone does not update installed copies. From the updated main branch or v0.1.1 source, rerun `./install.sh` with the same SwiftBar folder if used. Refresh SwiftBar.
2. If typing and pairing work, skip restoration. Otherwise use USB and only the original backup made before the issue on this exact device. If missing, stop and contact Keychron. Never create a new backup as a substitute.
3. Run `k1-rgb restore` once. Wait for verification before disconnecting. If verification fails, stop and seek support. After success, switch off for ten seconds, then test USB and Bluetooth.
4. On the affected K4, lighting recovered after a factory reset and re-pairing. A reset can clear settings and pairings. Check the exact model manual first. The cause is still under investigation.

- Only use `k1-rgb restore` with the original backup of this keyboard. Keep USB connected until verification finishes. [K4 physical shortcuts](https://www.keychron.com/blogs/news/k4-key-combinations)
- Retry a flaky read with `K1_SLOW=1 k1-rgb status`. If validation fails, stop writing and report the error. Never import someone else’s backup.
- State lives in `~/.local/share/k1-rgb`. After a forced interruption, compare `karabiner-before.json` there with `~/.config/karabiner/karabiner.json` before recovering any changes. Delete the local `karabiner-opt-in` marker to opt out.
- To update, pull the new source and rerun the same installer. To uninstall, remove the installed `k1rgb.1m.sh` from SwiftBar and the `~/.local/bin/k1-rgb` symlink. Keep the state directory until you have secured the backup. Revoke unused permissions.

## Development

Run `./tests/run.sh` to build the native helper and test the CLI and menu against simulated storage in a temporary home. No physical keyboard is used in CI. See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).

Released under [GPL-2.0-or-later](LICENSE). Protocol research and effect mapping draw on [OpenRGB’s Keychron controller](https://github.com/CalcProgrammer1/OpenRGB/tree/master/Controllers/KeychronKeyboardController), including work by Morgan Guimard. This project is unaffiliated with Keychron, OpenRGB or SwiftBar.
