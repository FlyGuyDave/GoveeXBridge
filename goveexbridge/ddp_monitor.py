"""Passive xLights DDP monitor.

Listens for DDP packets and assembles a configurable per-node channel buffer. It never
opens a Govee connection and never transmits lighting commands.
"""
from __future__ import annotations

import argparse
import logging
import math
import socket
import time
from dataclasses import dataclass
from typing import Sequence

from .ddp import DDPData, DDPError, parse_ddp_packet

LOG = logging.getLogger("goveexbridge.ddp_monitor")


@dataclass(frozen=True)
class DDPObservation:
    packet: DDPData
    bytes_written: int
    clipped: bool
    frame_number: int
    frame_rate: float | None


class DDPMonitor:
    """Validate DDP v1 packets and maintain a persistent node-channel buffer."""

    def __init__(self, pixel_count: int, channels_per_node: int = 3) -> None:
        if not isinstance(pixel_count, int) or pixel_count <= 0:
            raise ValueError("pixel_count must be a positive integer")
        if not isinstance(channels_per_node, int) or not 1 <= channels_per_node <= 5:
            raise ValueError("channels_per_node must be an integer from 1 to 5")
        self.pixel_count = pixel_count
        self.channels_per_node = channels_per_node
        self.buffer = bytearray(pixel_count * channels_per_node)
        self.packet_count = 0
        self.payload_bytes = 0
        self.frame_count = 0
        self.last_push_time: float | None = None

    def handle(self, raw_packet: bytes, *, now: float | None = None) -> DDPObservation:
        parsed = parse_ddp_packet(raw_packet)
        if parsed.version != 1:
            raise DDPError(f"Unsupported DDP version {parsed.version}")

        current_time = time.monotonic() if now is None else now
        self.packet_count += 1
        self.payload_bytes += len(parsed.data)

        start = parsed.offset
        end = start + len(parsed.data)
        buffer_size = len(self.buffer)
        write_start = min(start, buffer_size)
        write_end = min(end, buffer_size)
        bytes_written = max(0, write_end - write_start)
        clipped = end > buffer_size

        if bytes_written:
            source_start = write_start - start
            self.buffer[write_start:write_end] = parsed.data[
                source_start:source_start + bytes_written
            ]

        frame_rate: float | None = None
        if parsed.push:
            self.frame_count += 1
            if self.last_push_time is not None:
                elapsed = current_time - self.last_push_time
                if elapsed > 0:
                    frame_rate = 1.0 / elapsed
            self.last_push_time = current_time

        return DDPObservation(
            packet=parsed,
            bytes_written=bytes_written,
            clipped=clipped,
            frame_number=self.frame_count,
            frame_rate=frame_rate,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Passively monitor xLights DDP traffic; no Govee commands are sent."
    )
    parser.add_argument("--bind", default="0.0.0.0", help="local interface to listen on (default: all interfaces)")
    parser.add_argument("--port", type=int, default=4048, help="DDP UDP port (default: 4048)")
    parser.add_argument("--pixels", type=int, default=400, help="expected number of nodes/pixels (default: 400)")
    parser.add_argument(
        "--channels-per-node",
        type=int,
        choices=range(1, 6),
        default=3,
        metavar="N",
        help="channels per node: 3=RGB, 4=RGBW, 5=RGBWW (default: 3)",
    )
    parser.add_argument("--verbose", action="store_true", help="log every received packet")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    if args.pixels <= 0:
        parser.error("--pixels must be positive")

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    monitor = DDPMonitor(args.pixels, args.channels_per_node)
    buffer_size = args.pixels * args.channels_per_node
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((args.bind, args.port))
    except OSError:
        sock.close()
        raise

    LOG.info(
        "Listening for xLights DDP on %s:%d; nodes=%d channels/node=%d buffer=%d bytes",
        args.bind,
        args.port,
        args.pixels,
        args.channels_per_node,
        buffer_size,
    )
    LOG.info("Passive mode only: no Govee controller is contacted and no lights are changed.")

    started = time.monotonic()
    try:
        while True:
            raw, source = sock.recvfrom(65535)
            try:
                observation = monitor.handle(raw)
            except (DDPError, ValueError) as exc:
                LOG.warning("Rejected packet from %s: %s", source, exc)
                continue

            packet = observation.packet
            if args.verbose:
                LOG.debug(
                    "DDP src=%s seq=%d type=%d dest=%d offset=%d bytes=%d push=%s written=%d clipped=%s",
                    source,
                    packet.sequence,
                    packet.data_type,
                    packet.destination,
                    packet.offset,
                    len(packet.data),
                    packet.push,
                    observation.bytes_written,
                    observation.clipped,
                )
            elif packet.push:
                rate = (
                    f"{observation.frame_rate:.1f} fps"
                    if observation.frame_rate is not None
                    else "first pushed frame"
                )
                LOG.info(
                    "Frame %d received | packets=%d | payload=%d bytes total | %s",
                    observation.frame_number,
                    monitor.packet_count,
                    monitor.payload_bytes,
                    rate,
                )

            if observation.clipped:
                LOG.warning(
                    "Packet data extended beyond configured buffer (%d bytes); excess ignored.",
                    buffer_size,
                )
    except KeyboardInterrupt:
        LOG.info("Stopping DDP monitor.")
    finally:
        sock.close()

    elapsed = max(time.monotonic() - started, 0.001)
    LOG.info(
        "Summary: %d packets, %d payload bytes, %d pushed frames in %.1fs (%.1f packets/s).",
        monitor.packet_count,
        monitor.payload_bytes,
        monitor.frame_count,
        elapsed,
        monitor.packet_count / elapsed,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
