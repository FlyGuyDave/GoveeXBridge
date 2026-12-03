# xLights setup (planned)

This guide will be expanded after the DDP receiver and a supported hardware profile pass end-to-end testing.

## Intended data path

~~~text
xLights
  | DDP over UDP
  v
GoveeXBridge host
  | model-specific Govee LAN commands
  v
Compatible Govee controller
  |
  v
RGBIC lighting
~~~

## Current prototype assumptions

- DDP input is planned on UDP port 4048 by default.
- The bridge host and Govee controller are on the same trusted LAN.
- The initial pixel model is a contiguous RGB stream.
- Initial segment averaging is a proportional box average.
- Model-specific output mapping is not implemented yet.

## Important

Do not configure a live xLights show against an unverified device profile. Start with dry-run packet inspection, then use a short, low-brightness test sequence with a known recovery method available.

## Details still required

- Verified DDP header and multi-packet behavior for the intended xLights output configuration.
- Universe and channel routing strategy.
- Physical zone count and direction.
- RGB channel order and RGBW conversion behavior.
- Frame rate and synchronization behavior.
- Live-stream start/stop and controller recovery lifecycle.
