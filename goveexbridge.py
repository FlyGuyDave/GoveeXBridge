#!/usr/bin/env python3
"""GoveeXBridge prototype: xLights DDP input -> experimental Govee Razer LAN output.

Safety defaults: dry-run only. H805A support and segment count are NOT yet verified.
"""
from __future__ import annotations
import argparse, base64, json, logging, socket, struct, threading, time
from dataclasses import dataclass
from typing import Optional

LOG = logging.getLogger("goveexbridge")
DDP_PORT = 4048
GOVEE_PORT = 4003

@dataclass
class Config:
    govee_ip: str
    segments: int = 10       # provisional; verify with H805A status/probing
    pixels: int = 400       # number of RGB pixels in xLights DDP stream
    brightness: float = 1.0
    gamma: float = 1.0
    ddp_bind: str = "0.0.0.0"
    ddp_port: int = DDP_PORT
    govee_port: int = GOVEE_PORT
    fps_limit: float = 25.0
    dry_run: bool = True

def ddp_payload(packet: bytes) -> tuple[int, bytes, bool]:
    """Parse one DDP v1 packet (10-byte header). Returns offset, data, push."""
    if len(packet) < 10:
        raise ValueError("DDP packet shorter than 10-byte header")
    flags = packet[0]
    version = (flags >> 6) & 0x03
    if version != 1:
        raise ValueError(f"Unsupported DDP version {version}")
    push = bool(flags & 0x01)
    offset = int.from_bytes(packet[4:8], "big")
    length = int.from_bytes(packet[8:10], "big")
    data = packet[10:]
    if length != len(data):
        raise ValueError(f"DDP length says {length}, received {len(data)}")
    if offset + length > 16_777_216:
        raise ValueError("DDP offset/length unreasonable")
    return offset, data, push

def average_segments(rgb: bytes, pixel_count: int, segments: int) -> list[tuple[int,int,int]]:
    """Box-average an RGB pixel stream into N evenly sized segments."""
    if segments < 1 or pixel_count < 1:
        raise ValueError("pixels and segments must be positive")
    needed = pixel_count * 3
    rgb = rgb[:needed].ljust(needed, b"\x00")
    out = []
    for s in range(segments):
        start = (s * pixel_count) // segments
        end = ((s + 1) * pixel_count) // segments
        if end <= start:
            end = min(pixel_count, start + 1)
        chunk = rgb[start*3:end*3]
        n = max(1, len(chunk)//3)
        out.append(tuple(sum(chunk[c::3]) // n for c in range(3)))
    return out

def build_razer_frame(colors: list[tuple[int,int,int]], stretch: int = 0) -> bytes:
    """Build documented experimental Razer 0xB0 frame with XOR checksum."""
    if not 1 <= len(colors) <= 255:
        raise ValueError("segment count must be 1..255")
    payload = bytes([stretch & 0x01, len(colors)]) + bytes(
        max(0, min(255, int(v))) for color in colors for v in color
    )
    frame = bytes([0xBB]) + len(payload).to_bytes(2, "big") + bytes([0xB0]) + payload
    checksum = 0
    for b in frame:
        checksum ^= b
    return frame + bytes([checksum])

def build_arm_frame(enabled: bool = True) -> bytes:
    frame = bytes([0xBB, 0x00, 0x01, 0xB1, 0x01 if enabled else 0x00])
    checksum = 0
    for b in frame:
        checksum ^= b
    return frame + bytes([checksum])

def govee_envelope(cmd: str, data: dict) -> bytes:
    return json.dumps({"msg":{"cmd":cmd,"data":data}}, separators=(",",":")).encode()

class GoveeClient:
    def __init__(self, ip: str, port: int = GOVEE_PORT, dry_run: bool = True):
        self.address = (ip, port)
        self.dry_run = dry_run
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_json(self, cmd: str, data: dict):
        payload = govee_envelope(cmd, data)
        if self.dry_run:
            LOG.info("DRY RUN -> %s:%d %s", *self.address, payload.decode())
        else:
            self.sock.sendto(payload, self.address)

    def send_raw(self, frame: bytes):
        data = {"pt": base64.b64encode(frame).decode("ascii")}
        self.send_json("razer", data)

    def arm_segments(self):
        self.send_raw(build_arm_frame(True))

    def stream(self, colors):
        self.send_raw(build_razer_frame(colors))

    def close(self):
        self.sock.close()

class DDPBridge:
    def __init__(self, cfg: Config, client: GoveeClient):
        self.cfg, self.client = cfg, client
        self.buffer = bytearray(cfg.pixels * 3)
        self.last_send = 0.0
        self.last_packet = 0.0
        self.lock = threading.Lock()
        self.packet_count = 0

    def handle(self, packet: bytes):
        offset, data, push = ddp_payload(packet)
        with self.lock:
            end = min(len(self.buffer), offset + len(data))
            if offset < len(self.buffer) and end > offset:
                self.buffer[offset:end] = data[:end-offset]
            self.packet_count += 1
            self.last_packet = time.monotonic()
            now = self.last_packet
            min_interval = 1.0 / max(1.0, self.cfg.fps_limit)
            if push or now - self.last_send >= min_interval:
                colors = average_segments(bytes(self.buffer), self.cfg.pixels, self.cfg.segments)
                self.last_send = now
            else:
                return
        self.client.stream(colors)

def discover(timeout: float = 2.0) -> list[dict]:
    """Send standard Govee LAN scan; returns replies received on UDP 4002."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(("", 4002))
    request = govee_envelope("scan", {"account_topic":"reserve"})
    sock.sendto(request, ("239.255.255.250", 4001))
    sock.settimeout(timeout)
    found = []
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            raw, addr = sock.recvfrom(65535)
            obj = json.loads(raw.decode(errors="replace"))
            data = obj.get("msg", {}).get("data", {})
            if data:
                data.setdefault("ip", addr[0])
                found.append(data)
        except socket.timeout:
            break
        except Exception as exc:
            LOG.debug("Ignoring discovery packet: %s", exc)
    sock.close()
    return found

def main():
    p = argparse.ArgumentParser(description="xLights DDP to Govee Razer bridge (experimental)")
    p.add_argument("--ip", help="H805A IP address; use --discover if unknown")
    p.add_argument("--discover", action="store_true")
    p.add_argument("--segments", type=int, default=10, help="Govee independently addressable zones (unverified default: 10)")
    p.add_argument("--pixels", type=int, default=400, help="RGB pixel count configured in xLights")
    p.add_argument("--bind", default="0.0.0.0")
    p.add_argument("--port", type=int, default=DDP_PORT)
    p.add_argument("--fps", type=float, default=25)
    p.add_argument("--live", action="store_true", help="Actually send Govee commands; otherwise dry-run")
    p.add_argument("--arm", action="store_true", help="Send experimental segment-channel arm command before streaming")
    p.add_argument("--status", action="store_true", help="Send standard devStatus query")
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    if args.discover:
        for item in discover():
            print(json.dumps(item, indent=2))
        if not args.ip:
            return
    if not args.ip:
        p.error("Supply --ip or use --discover")
    client = GoveeClient(args.ip, dry_run=not args.live)
    if args.status:
        client.send_json("devStatus", {})
        if not args.live:
            LOG.info("Dry-run: status query was not transmitted.")
    if args.arm:
        client.arm_segments()
        if not args.live:
            LOG.info("Dry-run: segment arm command was not transmitted.")
    cfg = Config(govee_ip=args.ip, segments=args.segments, pixels=args.pixels,
                 ddp_bind=args.bind, ddp_port=args.port, fps_limit=args.fps,
                 dry_run=not args.live)
    bridge = DDPBridge(cfg, client)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((args.bind, args.port))
    LOG.info("Listening for xLights DDP on %s:%d; Govee=%s; segments=%d; pixels=%d; mode=%s",
             args.bind, args.port, args.ip, args.segments, args.pixels,
             "LIVE" if args.live else "DRY-RUN")
    LOG.warning("H805A Razer/segment compatibility is unverified. Start without --live first.")
    try:
        while True:
            packet, source = sock.recvfrom(65535)
            try:
                bridge.handle(packet)
            except Exception as exc:
                LOG.warning("Ignored packet from %s: %s", source, exc)
    except KeyboardInterrupt:
        LOG.info("Stopping")
    finally:
        sock.close()
        client.close()

if __name__ == "__main__":
    main()
