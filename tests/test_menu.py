import runpy
import unittest
from unittest.mock import patch

import menu
from effects import DIRECTIONS, MULTI, NAMES, ORIGINAL, describe, effect

k = runpy.run_path("keychron")


class Menu(unittest.TestCase):
    def test_groups(self):
        grouped = [n for g in menu.GROUPS.values() for n in g] + [7]
        self.assertEqual(sorted(grouped), list(range(2, 20)))

    def test_profiles(self):
        current = ORIGINAL
        for mode in NAMES:
            for direction in DIRECTIONS.get(mode, (0,)):
                for level in range(16):
                    for speed in range(16):
                        for multi in [True] if mode in MULTI else [False, True]:
                            target = effect(
                                current,
                                mode,
                                bytes.fromhex("cc1144"),
                                multi,
                                level,
                                speed,
                                direction,
                            )
                            self.assertEqual(k["validate"](target), target)
                            self.assertEqual(target[320:1088], ORIGINAL[320:1088])
                            self.assertEqual(
                                target[(mode - 1) * 16 : mode * 16], target[-64:-48]
                            )
                            current = target

    def test_transitions(self):
        data = k["static"](ORIGINAL, bytes.fromhex("ff0000"))
        for n in NAMES:
            for action, value in [
                ("mode", n),
                ("color", "00ff00"),
                ("level", 0),
                ("level", 15),
                ("multi", ""),
            ]:
                _, m, h, r, l, s, d = menu.request(describe(data), action, value)
                data = k["validate"](
                    effect(
                        data, int(m), bytes.fromhex(h), int(r), int(l), int(s), int(d)
                    )
                )

    def test_no_polling(self):
        import contextlib
        import io

        with (
            patch("subprocess.run", side_effect=AssertionError),
            contextlib.redirect_stdout(io.StringIO()) as text,
        ):
            menu.menu()
        self.assertIn("Keychron K1", text.getvalue())

    def test_invalid(self):
        for i in [20, 405, 1105]:
            data = bytearray(k["static"](ORIGINAL, b"abc"))
            data[i] ^= 1
            with self.assertRaises(ValueError):
                k["validate"](bytes(data))


unittest.main()
