#!/usr/bin/env python3

import base64
import json
import socket
import time

GOVEE_IP = "192.168.1.234"
GOVEE_PORT = 4003
FPS = 10
TEST_SECONDS = 5
SEGMENTS = 10

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def checksum(data):
    result = 0
    for byte in data:
        result ^= byte
    return result

def send_frame(frame):
    packet = {
        "msg": {
            "cmd": "razer",
            "data": {"pt": base64.b64encode(frame).decode()}
        }
    }
    sock.sendto(
        json.dumps(packet, separators=(",", ":")).encode(),
        (GOVEE_IP, GOVEE_PORT)
    )

def build_frame(command, payload):
    frame = (
        bytes([0xBB])
        + len(payload).to_bytes(2, "big")
        + bytes([command])
        + payload
    )
    return frame + bytes([checksum(frame)])

def arm(enabled):
    payload = bytes([0x01 if enabled else 0x00])
    send_frame(build_frame(0xB1, payload))

def stream_pattern():
    # Alternating green and blue across ten zones.
    colors = []
    for i in range(SEGMENTS):
        colors.extend([0, 255, 0] if i % 2 == 0 else [0, 0, 255])

    payload = bytes([0x00, SEGMENTS] + colors)
    send_frame(build_frame(0xB0, payload))

print(f"Testing Govee H805A at {GOVEE_IP}")
print("Arming controller...")
try:
    arm(True)
    time.sleep(1.5)

    print("Streaming alternating GREEN / BLUE...")
    interval = 1 / FPS
    end_time = time.monotonic() + TEST_SECONDS

    while time.monotonic() < end_time:
        stream_pattern()
        time.sleep(interval)

    print("Test complete.")

finally:
    print("Disarming controller...")
    try:
        arm(False)
    finally:
        sock.close()

print("Diagnostic finished.")
print("If the lights remain off, toggle power in the Govee app.")
