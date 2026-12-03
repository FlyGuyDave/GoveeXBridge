"""GoveeXBridge: experimental xLights-to-Govee LAN integration."""

__version__ = "0.1.0"

from .protocol import build_arm_frame, build_razer_frame
from .ddp import parse_ddp_packet, average_rgb_segments


def ddp_payload(packet):
    """Legacy-compatible DDP parser interface."""
    parsed = parse_ddp_packet(packet)
    return parsed.offset, parsed.data, parsed.push


def average_segments(rgb_data, pixel_count, segment_count):
    """Legacy-compatible RGB segment averaging interface."""
    return average_rgb_segments(rgb_data, pixel_count, segment_count)
