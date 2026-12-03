# Protocol research notes

This document separates direct observations from community-derived protocol descriptions and unverified assumptions.

## Observed on the test H805A

The following were tested on one H805A controller with LAN control enabled:

- Govee LAN commands were sent to UDP port 4003.
- Status replies were received by a local listener on UDP port 4002.
- The devStatus and status commands returned JSON status data.
- The colorwc standard LAN command changed the lights to a solid color.
- The JSON command wrapper for experimental Razer frames was accepted.
- Sending a candidate B1 frame changed the device's reported Razer armed state. Arming also caused the lights to go dark during the test.
- The candidate B0 frame builder produced packets that were sent repeatedly to the controller. In the latest alternating green/blue test, the user reported that the installation appeared solid red rather than showing the expected pattern.

Separate photos show distinct red, green, cyan/blue, and purple areas along different roofline runs, but we have not established that those images show the direct output of the B0 test rather than a restored Govee scene or another lighting state. The B0 result therefore remains inconclusive.

## Candidate Razer frame layout

Community reverse-engineering references describe this general structure:

~~~text
BB | length high | length low | command | payload | XOR checksum
~~~

Commands under investigation:

- B1: Razer mode enable/disable, with a one-byte boolean payload.
- B0: LED color data. The candidate payload begins with a mode/stretch byte and a color-count byte, followed by RGB triples.

The current builders implement this candidate format. Their inclusion documents the experiment; it does not assert that every Govee controller uses this format.

## Community references

These are community references, not official H805A protocol specifications:

- OpenRGB Govee/Razer protocol discussion: https://gitlab.com/CalcProgrammer1/OpenRGB/-/merge_requests/2172
- GoveeDreamView project: https://github.com/LeoSko/GoveeDreamView
- Govee Razer LED experiments: https://github.com/bochelork/govee_razer_led
- Hypercolor Govee compatibility notes: https://hyperb1iss.github.io/hypercolor/hardware/govee/

A separate H70B3 reverse-engineering write-up is not proof of H805A behavior and should be treated only as a comparison point.

## Open questions

1. Does the H805A accept the candidate B0 format exactly as described?
2. What does the B0 color-count field represent on this hardware?
3. What segment count produces stable, independently addressable physical regions?
4. Are RGB values mapped directly, or is there an RGBW conversion or channel transformation?
5. What frame rate and keep-alive interval are reliable?
6. Does the controller reliably leave Razer mode after a timeout?
7. Does the existing Govee scene resume after disarming or restoring power?

## Test discipline

For each experiment, record the model and firmware, exact frame bytes and JSON wrapper, arm/disarm sequence, delay before the first color frame, frame rate and duration, physical result, and recovery behavior.

Change one variable at a time.
