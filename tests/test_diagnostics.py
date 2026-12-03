import unittest

from goveexbridge.diagnostics import (
    build_diagnostic_colors,
    frames_for_test,
    parse_color,
)
from goveexbridge.protocol import build_razer_frame, xor_checksum


class TestDiagnosticColors(unittest.TestCase):
    def test_named_and_hex_colors(self):
        self.assertEqual(parse_color("red"), (255, 0, 0))
        self.assertEqual(parse_color("#12a0FF"), (18, 160, 255))
        self.assertEqual(parse_color("00ff10"), (0, 255, 16))

    def test_invalid_color_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_color("#12FG00")
        with self.assertRaises(ValueError):
            parse_color("orange")

    def test_solid_pattern_repeats_one_color(self):
        self.assertEqual(
            build_diagnostic_colors("solid", 3, color=(12, 34, 56)),
            [(12, 34, 56)] * 3,
        )

    def test_alternating_pattern(self):
        self.assertEqual(
            build_diagnostic_colors(
                "alternating", 5, color=(255, 0, 0), alternate_color=(0, 0, 255)
            ),
            [
                (255, 0, 0),
                (0, 0, 255),
                (255, 0, 0),
                (0, 0, 255),
                (255, 0, 0),
            ],
        )

    def test_rainbow_cycles(self):
        colors = build_diagnostic_colors("rainbow", 7)
        self.assertEqual(colors[0], colors[6])
        self.assertEqual(len(colors), 7)

    def test_entry_count_and_pattern_validation(self):
        for count in (0, 256):
            with self.assertRaises(ValueError):
                build_diagnostic_colors("solid", count)
        with self.assertRaises(ValueError):
            build_diagnostic_colors("unknown", 1)

    def test_diagnostic_frame_uses_existing_protocol_builder(self):
        colors = build_diagnostic_colors("alternating", 2)
        frame = build_razer_frame(colors)
        self.assertEqual(frame[0], 0xBB)
        self.assertEqual(frame[3], 0xB0)
        self.assertEqual(frame[-1], xor_checksum(frame[:-1]))


class TestFrameTiming(unittest.TestCase):
    def test_frame_count_rounds_up(self):
        self.assertEqual(frames_for_test(5, 3), 15)
        self.assertEqual(frames_for_test(2, 0.3), 1)

    def test_fps_bounds(self):
        for fps in (0, 0.1, 30.1, float("inf")):
            with self.assertRaises(ValueError):
                frames_for_test(fps, 1)

    def test_duration_bounds(self):
        for duration in (0, 0.1, 30.1, float("nan")):
            with self.assertRaises(ValueError):
                frames_for_test(5, duration)


if __name__ == "__main__":
    unittest.main()
