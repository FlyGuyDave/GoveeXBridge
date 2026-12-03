# GoveeXBridge (prototype 0.1)

A small Ubuntu/Python bridge prototype:
**xLights DDP (UDP/4048) → Govee LAN Razer segment stream (UDP/4003)**.

## Critical compatibility note

This prototype is deliberately conservative. The standard Govee LAN API is documented, but the `razer` per-segment command is undocumented and model-dependent. **H805A support, the segment count, and RGB/RGBW behavior have NOT been verified.** Do not assume the H805A will accept this stream. The H805A is an RGBICW product; the current prototype sends RGB triples only.

The prototype defaults to **dry-run**. No Govee packets are transmitted unless `--live` is explicitly supplied.

## Ubuntu setup

```bash
sudo apt update
sudo apt install -y python3
unzip GoveeXBridge-0.1.zip
cd GoveeXBridge
python3 -m unittest discover -s tests -v
```

No third-party Python packages are required.

## Step 1: discover the H805A

Enable LAN Control in Govee Home, ensure the Ubuntu laptop and H805A are on the same LAN, then run:

```bash
python3 goveexbridge.py --discover
```

If multicast discovery fails, find the H805A IP in your router. The prototype currently uses multicast discovery only; directed discovery can be added later.

## Step 2: start safe DDP dry-run

Configure xLights to send DDP to the Ubuntu laptop's IP address, UDP port 4048. Then:

```bash
python3 goveexbridge.py --ip 192.168.1.XXX --pixels 400 --segments 10
```

The program listens for DDP and logs the Govee JSON packet it *would* send. It does not transmit to Govee.

`--pixels` must match the number of RGB pixels represented by the DDP stream. `--segments` is a provisional number of independently addressable Govee zones, not the physical LED count.

## Step 3: probe standard status (live network action)

Only after confirming the IP belongs to your own H805A:

```bash
python3 goveexbridge.py --ip 192.168.1.XXX --status --live
```

This sends the standard `devStatus` query to UDP/4003. The first prototype does not yet implement a reply listener for status responses.

## Step 4: experimental segment arm

Only after the H805A's compatibility is established:

```bash
python3 goveexbridge.py --ip 192.168.1.XXX --arm --live
```

This sends the undocumented Razer `B1` segment-channel arm frame. A silent response is not proof either way; query the device's undocumented `status` capability descriptor and inspect the returned `pt` frame with a protocol probe before enabling continuous streaming.

## Step 5: live streaming (NOT YET RECOMMENDED)

The `--live` flag enables actual Razer datagrams. Do not use it until:
1. H805A accepts the arm frame.
2. Its status/capability data confirms a segment channel.
3. The correct segment count and frame dialect are established.
4. You have a way to return the device to normal Govee operation.

Then test at low frame rate and low brightness in a controlled setting.

## xLights DDP setup

- Add an Ethernet controller/output using DDP.
- Set the destination IP to the Ubuntu laptop's LAN IP.
- Set the output port to UDP 4048.
- Use a contiguous RGB pixel range matching `--pixels`.
- The bridge currently box-averages the DDP pixel range into `--segments` color zones. It does not yet map arbitrary xLights model coordinates or multiple universes.

## Current limitations

- H805A Razer compatibility unknown.
- RGBW / white-channel control not implemented.
- No DDP multi-source isolation or multi-universe routing yet.
- No web dashboard yet.
- No device status response parser yet.
- No brightness/gamma calibration UI yet.
- The DDP buffer assumes one contiguous RGB pixel range beginning at offset 0.
- Segment count defaults to 10 only as a test value; it is not a claim about H805A.

## Network safety

Govee LAN control is unauthenticated and unencrypted. Keep the device and bridge on a trusted home/lighting LAN; do not expose UDP ports 4001–4003 to the internet. Consider a dedicated VLAN or firewall rules.

## Protocol references

- Govee official WLAN/LAN guide: https://app-h5.govee.com/user-manual/wlan-guide
- Govee Toolkit LAN protocol notes: https://github.com/damient/govee-toolkit/blob/main/docs/protocol/lan.md
- GoveeDreamView Razer protocol example: https://github.com/LeoSko/GoveeDreamView

This is an interoperability experiment, not an official Govee or xLights product.
