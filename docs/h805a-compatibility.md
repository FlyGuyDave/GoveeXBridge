# Govee H805A compatibility

## Current result

**Status: experimental; multicolor output observed, exact zoned control unverified.**

One H805A installation has been tested with the candidate Govee LAN Razer protocol. B1 arm/disarm frames affected the controller's reported state. Arming caused the lights to go dark in the observed setup. Repeated B0 data frames subsequently produced visible multicolor areas along the installed roofline.

The test photos show distinguishable red, green, cyan/blue, and purple regions. This supports the conclusion that multicolor output is possible during the test. It does not establish that each transmitted RGB triple maps one-to-one to a physical zone.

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
- A repeated B0 stream was followed by visible multicolor regions.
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
