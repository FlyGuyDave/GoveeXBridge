import unittest

from goveexbridge.ddp import DDPError
from goveexbridge.ddp_monitor import DDPMonitor


def make_ddp(
    data: bytes,
    *,
    offset: int = 0,
    push: bool = True,
    version: int = 1,
    sequence: int = 1,
) -> bytes:
    flags = ((version & 0x03) << 6) | (0x01 if push else 0x00)
    header = (
        bytes((flags, sequence, 0x01, 0x00))
        + offset.to_bytes(4, "big")
        + len(data).to_bytes(2, "big")
    )
    return header + data


class TestDDPMonitor(unittest.TestCase):
    def test_updates_rgb_buffer_and_counts_pushed_frame(self):
        monitor = DDPMonitor(pixel_count=2)
        observation = monitor.handle(
            make_ddp(bytes((255, 0, 0, 0, 0, 255))), now=10.0
        )
        self.assertEqual(bytes(monitor.buffer), bytes((255, 0, 0, 0, 0, 255)))
        self.assertEqual(observation.bytes_written, 6)
        self.assertFalse(observation.clipped)
        self.assertEqual(observation.frame_number, 1)
        self.assertIsNone(observation.frame_rate)

    def test_supports_four_channel_rgbw_nodes(self):
        monitor = DDPMonitor(pixel_count=72, channels_per_node=4)
        self.assertEqual(len(monitor.buffer), 288)
        frame = bytes(range(256)) + bytes(range(32))
        observation = monitor.handle(make_ddp(frame), now=1.0)
        self.assertEqual(observation.bytes_written, 288)
        self.assertFalse(observation.clipped)
        self.assertEqual(bytes(monitor.buffer), frame)

    def test_supports_five_channel_rgbww_nodes(self):
        monitor = DDPMonitor(pixel_count=72, channels_per_node=5)
        self.assertEqual(len(monitor.buffer), 360)

    def test_invalid_buffer_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            DDPMonitor(pixel_count=0)
        with self.assertRaises(ValueError):
            DDPMonitor(pixel_count=2, channels_per_node=6)

    def test_partial_packets_assemble_by_byte_offset(self):
        monitor = DDPMonitor(pixel_count=2)
        monitor.handle(make_ddp(bytes((255, 0, 0)), push=False, offset=0), now=1.0)
        observation = monitor.handle(
            make_ddp(bytes((0, 0, 255)), push=True, offset=3), now=1.1
        )
        self.assertEqual(bytes(monitor.buffer), bytes((255, 0, 0, 0, 0, 255)))
        self.assertEqual(observation.frame_number, 1)

    def test_frame_rate_uses_push_interval(self):
        monitor = DDPMonitor(pixel_count=1)
        monitor.handle(make_ddp(bytes((1, 2, 3))), now=2.0)
        observation = monitor.handle(make_ddp(bytes((4, 5, 6))), now=2.2)
        self.assertAlmostEqual(observation.frame_rate, 5.0)

    def test_packet_beyond_buffer_is_clipped(self):
        monitor = DDPMonitor(pixel_count=1)
        observation = monitor.handle(
            make_ddp(bytes((1, 2, 3, 4, 5, 6)), offset=0), now=1.0
        )
        self.assertEqual(observation.bytes_written, 3)
        self.assertTrue(observation.clipped)
        self.assertEqual(bytes(monitor.buffer), bytes((1, 2, 3)))

    def test_packet_starting_after_buffer_writes_nothing(self):
        monitor = DDPMonitor(pixel_count=1)
        observation = monitor.handle(
            make_ddp(bytes((1, 2, 3)), offset=12), now=1.0
        )
        self.assertEqual(observation.bytes_written, 0)
        self.assertTrue(observation.clipped)

    def test_non_v1_packet_is_rejected(self):
        monitor = DDPMonitor(pixel_count=1)
        with self.assertRaises(DDPError):
            monitor.handle(make_ddp(bytes((1, 2, 3)), version=2))


if __name__ == "__main__":
    unittest.main()
