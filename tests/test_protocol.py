import base64
import json
import unittest

from goveexbridge.protocol import (
    build_arm_frame,
    build_govee_envelope,
    build_razer_envelope,
    build_razer_frame,
    xor_checksum,
)


class TestProtocol(unittest.TestCase):
    def test_arm_frames_match_observed_bytes(self):
        self.assertEqual(build_arm_frame(True), bytes.fromhex("bb 00 01 b1 01 0a"))
        self.assertEqual(build_arm_frame(False), bytes.fromhex("bb 00 01 b1 00 0b"))

    def test_single_red_b0_frame(self):
        expected = bytes.fromhex("bb 00 05 b0 00 01 ff 00 00 51")
        self.assertEqual(build_razer_frame([(255, 0, 0)]), expected)

    def test_multiple_colors(self):
        frame = build_razer_frame([(0, 255, 0), (0, 0, 255)])
        self.assertEqual(frame[:6], bytes.fromhex("bb 00 08 b0 00 02"))
        self.assertEqual(frame[-1], xor_checksum(frame[:-1]))

    def test_bad_channel_is_rejected(self):
        with self.assertRaises(ValueError):
            build_razer_frame([(256, 0, 0)])

    def test_envelope_round_trip(self):
        frame = build_arm_frame(True)
        envelope = json.loads(build_razer_envelope(frame))
        decoded = base64.b64decode(envelope["msg"]["data"]["pt"])
        self.assertEqual(decoded, frame)

    def test_standard_envelope(self):
        result = json.loads(build_govee_envelope("devStatus", {}))
        self.assertEqual(result, {"msg": {"cmd": "devStatus", "data": {}}})


if __name__ == "__main__":
    unittest.main()
