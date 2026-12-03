"""Minimal DDP packet parsing and RGB pixel segmentation helpers."""
from __future__ import annotations

from dataclasses import dataclass

DDP_HEADER_SIZE = 10
DDP_MAX_OFFSET = 16_777_216


class DDPError(ValueError):
    """Raised when a DDP packet is malformed."""


@dataclass(frozen=True)
class DDPData:
    sequence: int
    data_type: int
    destination: int
    offset: int
    data: bytes
    push: bool
    version: int


def parse_ddp_packet(packet: bytes) -> DDPData:
    """Parse the 10-byte DDP header and payload.

    Multi-universe routing, timecode, synchronization, and multiple sources
    are outside this first parser's scope.
    """
    if len(packet) < DDP_HEADER_SIZE:
        raise DDPError(f"DDP packet must be at least {DDP_HEADER_SIZE} bytes")

    flags = packet[0]
    version = (flags >> 6) & 0x03
    push = bool(flags & 0x01)
    sequence = packet[1]
    data_type = packet[2]
    destination = packet[3]
    offset = int.from_bytes(packet[4:8], "big")
    length = int.from_bytes(packet[8:10], "big")
    data = packet[DDP_HEADER_SIZE:]

    if length != len(data):
        raise DDPError(
            f"DDP payload length says {length} bytes, received {len(data)}"
        )
    if offset + length > DDP_MAX_OFFSET:
        raise DDPError("DDP payload exceeds supported offset range")

    return DDPData(
        sequence=sequence,
        data_type=data_type,
        destination=destination,
        offset=offset,
        data=data,
        push=push,
        version=version,
    )


def average_rgb_segments(
    rgb_data: bytes, pixel_count: int, segment_count: int
) -> list[tuple[int, int, int]]:
    """Box-average contiguous RGB pixels into equal proportional segments.

    This is a generic placeholder mapping, not a measured representation of
    any particular Govee product's physical zones.
    """
    if pixel_count <= 0:
        raise ValueError("pixel_count must be positive")
    if segment_count <= 0 or segment_count > pixel_count:
        raise ValueError("segment_count must be between 1 and pixel_count")
    if len(rgb_data) != pixel_count * 3:
        raise ValueError(
            f"Expected {pixel_count * 3} RGB bytes, got {len(rgb_data)}"
        )

    result: list[tuple[int, int, int]] = []
    for segment in range(segment_count):
        start = (segment * pixel_count) // segment_count
        end = ((segment + 1) * pixel_count) // segment_count
        totals = [0, 0, 0]
        for pixel in range(start, end):
            base = pixel * 3
            for channel in range(3):
                totals[channel] += rgb_data[base + channel]
        count = end - start
        result.append(tuple((value + count // 2) // count for value in totals))
    return result
