import unittest
from goveexbridge import build_arm_frame, build_razer_frame, ddp_payload, average_segments

class ProtocolTests(unittest.TestCase):
    def test_arm_checksum(self):
        frame = build_arm_frame(True)
        self.assertEqual(frame, bytes([0xBB,0,1,0xB1,1,0x0A]))

    def test_razer_length_and_checksum(self):
        frame = build_razer_frame([(255,0,0),(0,255,0)])
        self.assertEqual(frame[:4], bytes([0xBB,0,8,0xB0]))
        self.assertEqual(frame[-1], __import__("functools").reduce(lambda a,b:a^b, frame[:-1], 0))

    def test_ddp(self):
        payload = bytes([255,0,0,0,255,0])
        packet = bytes([0x41,1,0x01,0]) + (0).to_bytes(4,"big") + len(payload).to_bytes(2,"big") + payload
        self.assertEqual(ddp_payload(packet), (0,payload,True))

    def test_average(self):
        self.assertEqual(average_segments(bytes([255,0,0, 0,255,0]), 2, 2),
                         [(255,0,0),(0,255,0)])

if __name__ == "__main__":
    unittest.main()
