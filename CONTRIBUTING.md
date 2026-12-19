# Contributing

English and Spanish are welcome. Start with an issue for new hardware support or protocol changes. Describe the exact keyboard revision, layout, transport and the smallest reproducible example.

1. Fork the project, create a topic branch and keep the change focused.
2. Run `./tests/run.sh` on macOS. It builds with warnings as errors and substitutes a simulated HID device before exercising the CLI. Use synthetic fixtures for new tests.
3. Keep USB matching strict, preserve untouched LED pages and verify rollback. Do not add key capture, firmware commands, network access or automatic permission changes.
4. For hardware tests, use your own backup and one matching device. Document the prior state, command, observed LED behavior and restoration separately from byte comparisons.
5. Open a pull request with tests and documentation. Explain which steps you could not verify. Never attach private configuration, real device dumps, credentials or serial numbers.

Implementation lives in `src/hid.c` (IOKit), `src/effects.py` (record encoding), `src/keychron` (transactions) and `src/menu.py` (SwiftBar). Keep the CLI usable without SwiftBar or Karabiner.

Contributions are licensed under GPL-2.0-or-later. Credit upstream work and include compatible notices. Be respectful, focus feedback on the work and protect other contributors’ privacy. Harassment, threats and disclosure of personal information are unacceptable. Maintainers may moderate or remove abusive content.
