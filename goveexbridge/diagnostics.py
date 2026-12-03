"""Safe, repeatable diagnostics for the experimental Govee Razer path.

The CLI is dry-run by default. B0 entry counts are protocol values under
investigation; they are not assumed to equal physical zones or LEDs.
"""
from __future__ import annotations

import argparse
import logging
import math
import time
from typing import Sequence

from .govee import GoveeClient
from .protocol import build_arm_frame, build_razer_frame

LOG = logging.getLogger("goveexbridge.diagnostics")

PALETTE: dict[str, tuple[int, int, int]] = {
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "cyan": (0, 255, 255),
    "magenta": (255, 0, 255),
    "yellow": (255, 255, 0),
    "white": (255, 255, 255),
    "black": (0, 0, 0),
}

RAINBOW: tuple[tuple[int, int, int], ...] = (
    PALETTE["red"],
    PALETTE["yellow"],
    PALETTE["green"],
    PALETTE["cyan"],
    PALETTE["blue"],
    PALETTE["magenta"],
)


def parse_color(value: str) -> tuple[int, int, int]:
    """Parse a named color or an RGB hex value such as '#12A0FF'."""
    normalized = value.strip().lower()
    if normalized in PALETTE:
        return PALETTE[normalized]
    if normalized.startswith("#"):
        normalized = normalized[1:]
    if len(normalized) != 6:
        raise ValueError("color must be a known name or six hex digits (RRGGBB)")
    try:
        channels = tuple(
            int(normalized[index:index + 2], 16) for index in (0, 2, 4)
        )
    except ValueError as exc:
        raise ValueError("hex color must contain only 0-9 and A-F") from exc
    return channels  # type: ignore[return-value]


def build_diagnostic_colors(
    pattern: str,
    count: int,
    *,
    color: tuple[int, int, int] = PALETTE["red"],
    alternate_color: tuple[int, int, int] = PALETTE["blue"],
) -> list[tuple[int, int, int]]:
    """Build one deterministic B0 RGB-entry list for a diagnostic pattern."""
    if not 1 <= count <= 255:
        raise ValueError("B0 entry count must be between 1 and 255")
    if pattern == "solid":
        return [color] * count
    if pattern == "alternating":
        return [
            color if index % 2 == 0 else alternate_color
            for index in range(count)
        ]
    if pattern == "rainbow":
        return [RAINBOW[index % len(RAINBOW)] for index in range(count)]
    raise ValueError("pattern must be solid, alternating, or rainbow")


def frames_for_test(fps: float, duration: float) -> int:
    """Return the number of frames needed for the requested test window."""
    if not math.isfinite(fps) or not 0.2 <= fps <= 30:
        raise ValueError("FPS must be between 0.2 and 30")
    if not math.isfinite(duration) or not 0.2 <= duration <= 30:
        raise ValueError("duration must be between 0.2 and 30 seconds")
    return max(1, math.ceil(fps * duration))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run a safe, repeatable Govee Razer protocol diagnostic."
    )
    parser.add_argument("--ip", help="Govee controller IP (required with --live)")
    parser.add_argument("--port", type=int, default=4003, help="Govee UDP port (default: 4003)")
    parser.add_argument(
        "--entries",
        type=int,
        default=6,
        help="number of RGB entries in the experimental B0 frame (default: 6; not a verified physical zone count)",
    )
    parser.add_argument(
        "--pattern",
        choices=("solid", "alternating", "rainbow"),
        default="solid",
        help="diagnostic pattern (default: solid)",
    )
    parser.add_argument("--color", default="red", help="primary color name or #RRGGBB (default: red)")
    parser.add_argument("--color2", default="blue", help="alternate color name or #RRGGBB (default: blue)")
    parser.add_argument("--stretch", type=int, choices=(0, 1), default=0)
    parser.add_argument("--fps", type=float, default=5.0, help="repeat rate, 0.2-30 FPS (default: 5)")
    parser.add_argument("--duration", type=float, default=3.0, help="test length, 0.2-30 seconds (default: 3)")
    parser.add_argument("--arm-delay", type=float, default=1.0, help="seconds between B1 arm and first B0 frame (default: 1)")
    parser.add_argument(
        "--disarm-only",
        action="store_true",
        help="send only the experimental B1 disarm frame; still requires --live to transmit",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="actually transmit UDP packets; without this flag, no network traffic is sent",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    if not math.isfinite(args.arm_delay) or not 0 <= args.arm_delay <= 10:
        parser.error("--arm-delay must be between 0 and 10 seconds")
    if args.live and not args.ip:
        parser.error("--live requires --ip")

    if args.disarm_only:
        if args.live:
            with GoveeClient(args.ip, args.port, dry_run=False) as client:
                client.send_razer(build_arm_frame(False))
            LOG.warning("Disarm frame transmitted; verify normal Govee app control.")
        else:
            LOG.info("DRY RUN: disarm frame was not transmitted: %s", build_arm_frame(False).hex(" "))
        return 0

    try:
        primary = parse_color(args.color)
        secondary = parse_color(args.color2)
        colors = build_diagnostic_colors(
            args.pattern,
            args.entries,
            color=primary,
            alternate_color=secondary,
        )
        frame_count = frames_for_test(args.fps, args.duration)
        frame = build_razer_frame(colors, stretch=args.stretch)
    except ValueError as exc:
        parser.error(str(exc))

    LOG.info(
        "%s | target=%s:%d | pattern=%s | B0 entries=%d | fps=%.2f | duration=%.2fs",
        "LIVE" if args.live else "DRY RUN",
        args.ip or "(not selected)",
        args.port,
        args.pattern,
        args.entries,
        args.fps,
        args.duration,
    )
    LOG.info("RGB entries: %s", colors)
    LOG.info("B1 arm bytes: %s", build_arm_frame(True).hex(" "))
    LOG.info("B0 frame bytes: %s", frame.hex(" "))
    LOG.info("Planned B0 frames: %d", frame_count)

    if not args.live:
        LOG.info("No network traffic sent. Add --live and --ip to transmit.")
        return 0

    client = GoveeClient(args.ip, args.port, dry_run=False)
    armed = False
    try:
        client.send_razer(build_arm_frame(True))
        armed = True
        LOG.warning("B1 arm frame sent; this may interrupt the active Govee effect.")
        time.sleep(args.arm_delay)

        started = time.monotonic()
        for index in range(frame_count):
            client.send_razer(frame)
            next_tick = started + ((index + 1) / args.fps)
            delay = next_tick - time.monotonic()
            if delay > 0 and index + 1 < frame_count:
                time.sleep(delay)
        LOG.info("Diagnostic stream complete: %d B0 frames sent.", frame_count)
    finally:
        if armed:
            try:
                client.send_razer(build_arm_frame(False))
                LOG.info("B1 disarm frame sent.")
            except OSError:
                LOG.exception("Could not send the disarm frame; use the Govee app to recover.")
        client.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
