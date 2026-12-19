import runpy
import unittest

k = runpy.run_path("keychron")
base = k["BASE"]


class K1(unittest.TestCase):
    def test_color(self):
        a = k["static"](base, k["rgb"]("green"))
        self.assertEqual(a[1:4], b"\x00\xff\x00")
        self.assertEqual(a[:64], a[-64:])
        self.assertEqual(a[64:-64], base[64:-64])
        self.assertEqual(a[58], base[58])

    def test_brightness(self):
        self.assertEqual(k["static"](base, k["rgb"]("red"), 80)[9], 12)

    def test_reject(self):
        for data in [b"", base[:-1], bytes(1152), base[:-1] + b"x"]:
            with self.assertRaises(ValueError):
                k["validate"](data)

    def test_restore(self):
        self.assertEqual(k["validate"](base), base)

    def test_recovery(self):
        import contextlib
        from unittest.mock import Mock, patch

        green = k["static"](base, k["rgb"]("green"))
        run = Mock()
        with (
            patch.dict(
                k["main"].__globals__,
                dict(
                    session=lambda: contextlib.nullcontext(base),
                    read=Mock(side_effect=[base, base, base, base]),
                    atomic=Mock(),
                    run=run,
                ),
            ),
            patch("sys.argv", ["keychron", "color", "green"]),
            patch("time.sleep"),
        ):
            with self.assertRaises(ValueError):
                k["main"]()
        self.assertEqual([v.args[0] for v in run.call_args_list], [green, base])

    def test_busy_retry(self):
        from unittest.mock import Mock, patch

        read = Mock(side_effect=[RuntimeError("busy", 5), base])
        with (
            patch.dict(k["released"].__globals__, dict(read=read)),
            patch("time.sleep"),
        ):
            self.assertEqual(k["released"](), base)
        self.assertEqual(read.call_count, 2)

    def test_invalid_fast_read(self):
        from unittest.mock import Mock, patch

        run = Mock(side_effect=[b"bad", base])
        with patch.dict(k["read"].__globals__, dict(run=run)):
            self.assertEqual(k["read"](), base)
        run.assert_called_with(slow=True)


unittest.main()
