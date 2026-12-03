# xLights DDP input test

This is the first network-side checkpoint for GoveeXBridge. The monitor listens for xLights DDP v1 UDP packets, validates their headers, applies the payload at its DDP byte offset, and reports pushed-frame activity.

**It is passive:** it does not contact Govee, arm Razer mode, or change any lights.

## Start the listener on Ubuntu

For the 72-node, four-channel RGBW model:

```bash
python3 -m goveexbridge.ddp_monitor --bind 127.0.0.1 --port 4048 --pixels 72 --channels-per-node 4
```

The expected buffer is 72 nodes × 4 channels = **288 bytes**. For ordinary RGB nodes, omit `--channels-per-node` or set it to `3`. For RGBWW nodes, set it to `5`.

Use `--verbose` to see each packet's source, sequence, data type, offset, payload size, push flag, and buffer clipping status. The monitor does not require a Govee IP address.

## Point xLights at the local monitor

Because xLights and GoveeXBridge are running on the same Ubuntu machine, set the xLights DDP controller IP address to **127.0.0.1** and use UDP port **4048**. Make sure the xLights output is enabled and that its start channel / model assignment includes the pixels you want to test.

`127.0.0.1` is the loopback address: it routes packets directly between xLights and the monitor on this same computer. Do not enter `0.0.0.0` in xLights; that is a wildcard listener bind address, not a destination.

## What a successful test looks like

The monitor should log pushed frames and show a growing packet/payload count. With `--verbose`, offsets should fall within the configured buffer; packets that exceed it are reported as clipped.

For the 72-node RGBW test, a complete frame contains 288 channel bytes. xLights may split a frame across multiple DDP packets; the monitor assembles packet payloads by their byte offsets.

This establishes that xLights can reach the Ubuntu DDP listener. It does **not** prove Govee Razer compatibility or physical zone mapping. That is a separate test stage.

## Observed local test (December 2, 2026)

The passive monitor was run on the same Ubuntu machine as xLights, bound to `127.0.0.1:4048`, with a 72-node × 4-channel buffer (288 bytes).

The captured run ended with:

- 4,192 UDP packets received.
- 4,192 pushed frames counted.
- 1,207,296 payload bytes received (288 bytes per packet/frame).
- 416.9 seconds of monitor runtime.
- 10.1 packets/second averaged across the entire run, including periods without active output.
- During active bursts, the log showed approximately 19.6–20.0 pushed frames/second.
- No warning or error lines appeared in the captured run.

This verifies that the local listener accepted a sustained stream of correctly sized DDP-shaped packets and that the 288-byte buffer size matched each observed payload.

**Attribution caveat:** this run used the normal log level, which does not print the sender address. The test was performed with xLights configured for local DDP, but the captured output alone does not identify the sending process. Repeat with `--verbose` and compare Output to Lights OFF versus ON to conclusively attribute the traffic to xLights. Because the destination is loopback, this is traffic originating on the Ubuntu host; it is not a DDP stream arriving directly from the Govee controller.

This test does not validate RGBW channel order, WS2814 physical signaling, Govee B0 interpretation, physical zone mapping, or live Govee output.

## If no packets appear

1. Confirm the monitor is running and bound to `127.0.0.1:4048`.
2. Confirm the xLights DDP controller is configured with IP `127.0.0.1` and protocol `DDP`.
3. Confirm the monitor is still listening on UDP 4048.
4. Check that another process is not already bound to that port.
5. Start the xLights test output or run a sequence that drives the assigned model.

## Next integration step

Once DDP reception is confirmed, the bridge can map the assembled input buffer through the appropriate channel-order and segment-mapping logic, then feed candidate B0 frames to the diagnostic sender. Keep that output disabled until the DDP path is independently verified.
