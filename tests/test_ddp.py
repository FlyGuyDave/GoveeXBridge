import unittest

from goveexbridge.ddp import DDPError, average_rgb_segments, parse_ddp_packet


def make_ddp(data: bytes, *, offset: int = 0, push: bool = True) -> bytes:
    flags = 0x40 | (0x01 if push else 0x00)
    header = (
        bytes((flags, 0x12, 0x01, 0x00))
        + offset.to_bytes(4, "big")
        + len(data).to_bytes(2, "big")
    )
    return header + data


class TestDDPParser(unittest.TestCase):
    def test_parse_packet(self):
        parsed = parse_ddp_packet(make_ddp(bytes((1, 2, 3))))
        self.assertEqual(parsed.sequence, 0x12)
        self.assertEqual(parsed.data_type, 0x01)
        self.assertEqual(parsed.destination, 0)
        self.assertEqual(parsed.offset, 0)
        self.assertEqual(parsed.data, bytes((1, 2, 3)))
        self.assertTrue(parsed.push)
        self.assertEqual(parsed.version, 1)

    def test_offset_and_push(self):
        parsed = parse_ddp_packet(make_ddp(b"abc", offset=12, push=False))
        self.assertEqual(parsed.offset, 12)
        self.assertFalse(parsed.push)

    def test_short_packet_rejected(self):
        with self.assertRaises(DDPError):
            parse_ddp_packet(b"short")

    def test_length_mismatch_rejected(self):
        with self.assertRaises(DDPError):
            parse_ddp_packet(make_ddp(b"abc") + b"x")

    def test_offset_overflow_rejected(self):
        with self.assertRaises(DDPError):
            parse_ddp_packet(make_ddp(b"abc", offset=16_777_216))


class TestRGBSegments(unittest.TestCase):
    def test_two_pixels_into_two_segments(self):
        pixels = bytes((255, 0, 0, 0, 0, 255))
        self.assertEqual(
            average_rgb_segments(pixels, 2, 2),
            [(255, 0, 0), (0, 0, 255)],
        )

    def test_four_pixels_into_two_segments(self):
        pixels = bytes((255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255))
        self.assertEqual(
            average_rgb_segments(pixels, 4, 2),
            [(128, 128, 0), (128, 128, 255)],
        )

    def test_invalid_buffer_rejected(self):
        with self.assertRaises(ValueError):
            average_rgb_segments(b"abc", 2, 1)


if __name__ == "__main__":
    unittest.main()
