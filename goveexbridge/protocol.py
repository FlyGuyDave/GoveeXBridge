"""Experimental Govee Razer LAN frame builders.

The candidate B0/B1 layout is based on community reverse-engineering
references. H805A-specific compatibility and semantics are not guaranteed.
"""
from __future__ import annotations

import base64
import json
from typing import Iterable


def xor_checksum(data: bytes) -> int:
    """Return the XOR of every byte in data."""
    checksum = 0
    for value in data:
        checksum ^= value
    return checksum


def build_razer_frame(
    colors: Iterable[tuple[int, int, int]], *, stretch: int = 0
) -> bytes:
    """Build a candidate B0 frame containing RGB triples."""
    color_list = list(colors)
    if not 1 <= len(color_list) <= 255:
        raise ValueError("color count must be between 1 and 255")
    if stretch not in (0, 1):
        raise ValueError("stretch must be 0 or 1")

    payload = bytearray((stretch, len(color_list)))
    for color in color_list:
        if len(color) != 3:
            raise ValueError("each color must contain exactly 3 channels")
        for channel in color:
            if not isinstance(channel, int) or not 0 <= channel <= 255:
                raise ValueError("RGB channels must be integers from 0 to 255")
            payload.append(channel)

    frame = (
        bytes((0xBB,))
        + len(payload).to_bytes(2, "big")
        + bytes((0xB0,))
        + bytes(payload)
    )
    return frame + bytes((xor_checksum(frame),))


def build_arm_frame(enabled: bool = True) -> bytes:
    """Build a candidate B1 Razer enable/disable frame."""
    frame = bytes((0xBB, 0x00, 0x01, 0xB1, 0x01 if enabled else 0x00))
    return frame + bytes((xor_checksum(frame),))


def build_govee_envelope(command: str, data: dict) -> bytes:
    """Wrap a command in the observed Govee LAN JSON envelope."""
    return json.dumps(
        {"msg": {"cmd": command, "data": data}},
        separators=(",", ":"),
    ).encode("utf-8")


def build_razer_envelope(frame: bytes) -> bytes:
    """Wrap a raw Razer frame in the Govee LAN razer command."""
    encoded = base64.b64encode(frame).decode("ascii")
    return build_govee_envelope("razer", {"pt": encoded})
