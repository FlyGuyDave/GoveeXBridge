# Govee H805A compatibility

## Current result

**Status: experimental; B1 state change observed, B0 color-stream result inconclusive.**

One H805A installation has been tested with the candidate Govee LAN Razer protocol. B1 arm/disarm frames affected the controller's reported state. Arming caused the lights to go dark in the observed setup. A repeated alternating green/blue B0 test was reported as solid red rather than the expected alternating pattern.

Separate photos show distinguishable red, green, cyan/blue, and purple regions along the installed roofline, but we have not confirmed that these photos capture the direct output of the B0 test. They are not sufficient to claim independently addressable zones.

## Firmware recorded

| Component | Version |
|---|---|
| BLE hardware | 3.06.01 |
| BLE software | 1.02.04 |
| Wi-Fi hardware | 1.04.01 |
| Wi-Fi software | 1.02.06 |

## Known behavior and cautions

- LAN control was enabled for the test.
- Standard LAN commands were able to change lighting.
- Arming Razer mode caused the lights to go dark in the observed setup.
- A repeated alternating green/blue B0 test was reported as solid red; the meaning of that result is not yet understood.
- A known-good recovery path used disarm and standard Govee LAN commands; normal Govee app scene behavior resumed in the tested session.

## Not yet established

- Whether visible boundaries align with the transmitted B0 color entries.
- The correct entry count for this installation or model.
- RGBW handling.
- Maximum reliable update rate.
- Consistency across H805A firmware or hardware revisions.
- Whether similarly marketed Govee products share this controller behavior.

## Next recommended tests

1. Send the same color in every entry and confirm consistent output.
2. Send a low-count pattern with clearly distinct adjacent colors.
3. Increase the color count gradually while recording physical boundaries.
4. Test conservative frame rates, such as 5, 10, then 15 FPS.
5. Repeat arm/disarm and normal-scene recovery checks.
6. Record exact frame bytes and video for each test.
