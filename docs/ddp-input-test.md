# xLights DDP input test

This is the first network-side checkpoint for GoveeXBridge. The monitor listens for xLights DDP v1 UDP packets, validates their headers, applies the payload at its DDP byte offset, and reports pushed-frame activity.

**It is passive:** it does not contact Govee, arm Razer mode, or change any lights.

## Start the listener on Ubuntu

From the repository root:

```bash
python3 -m goveexbridge.ddp_monitor --bind 0.0.0.0 --port 4048 --pixels 400
```

Use `--verbose` to see each packet's source, sequence, data type, offset, payload size, push flag, and buffer clipping status.

The default buffer is 400 RGB pixels (1,200 bytes). Set `--pixels` to match the RGB pixel count you intend to send from xLights. The monitor does not require a Govee IP address.

## Point xLights at the Ubuntu machine

In the xLights network/controller configuration, add or select an output that sends **DDP** to the Ubuntu machine's LAN IP address, with UDP port **4048**. Use the RGB pixel count configured for the test. Make sure the xLights output is enabled and that its start channel / model assignment actually includes the pixels you want to test.

The Ubuntu address is the destination; `0.0.0.0` is only the listener's local bind address and should not be entered as xLights' destination.

If no packets appear:

1. Confirm xLights and Ubuntu are on the same reachable LAN.
2. Confirm the Ubuntu IP with `hostname -I`.
3. Confirm the monitor is still listening on UDP 4048.
4. Check that another process is not already bound to that port.
5. Check Ubuntu's firewall for inbound UDP 4048.
6. Start the xLights test output or run a sequence that drives the assigned model.

## What a successful test looks like

The monitor should log pushed frames and show a growing packet/payload count. With `--verbose`, offsets should fall within the configured RGB buffer; packets that exceed it are reported as clipped.

This establishes that xLights can reach the Ubuntu DDP listener. It does **not** prove Govee Razer compatibility or physical zone mapping. That is a separate test stage.

## Next integration step

Once DDP reception is confirmed, the bridge can map the assembled RGB buffer through the existing segment-averaging helper and feed candidate B0 frames to the diagnostic sender. Keep that output disabled until the DDP path is independently verified.
