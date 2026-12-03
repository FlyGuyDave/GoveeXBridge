# GoveeXBridge

**A community project exploring LAN-based integration between Govee RGBIC lighting and xLights.**

GoveeXBridge is an experimental bridge intended to receive DDP pixel data from [xLights](https://xlights.org/) and translate it into supported Govee LAN control messages.

The initial research target is the **Govee H805A outdoor RGBICW lighting controller**. The goal is to let compatible Govee installations participate in xLights shows while preserving normal Govee app operation for everyday lighting.

> **Experimental status:** This project is in protocol-research and proof-of-concept stage. H805A multi-zone/Razer compatibility, exact zone mapping, RGB/RGBW behavior, timing limits, and long-running reliability are not fully characterized. Do not assume another Govee model behaves the same way.

## Project goals

- Receive DDP pixel data from xLights over a local network.
- Translate pixel data into Govee LAN commands where the target model supports them.
- Keep standard Govee control separate from experimental streaming features.
- Document model and firmware compatibility from reproducible tests.
- Provide safe recovery paths back to ordinary Govee operation.
- Make findings useful to the wider xLights community.

## Current research status

These are observations from hands-on testing with one H805A installation, not a general compatibility guarantee.

| Capability | Status | Notes |
|---|---|---|
| Standard Govee LAN communication | Confirmed | Commands sent to UDP 4003; status replies observed on local UDP 4002. |
| devStatus / status queries | Confirmed | H805A returned power, brightness, and an opaque pt payload. |
| Standard colorwc command | Confirmed | Solid-color control physically verified. |
| Razer B1 arm/disarm frame | Observed | Controller status reflected armed/disarmed state. Arming caused lights to go dark in the tested setup. |
| Razer B0 candidate stream | Inconclusive | The repeated alternating green/blue test was reported as solid red. Separate photos show multiple colors, but have not been conclusively tied to the transmitted test pattern. |
| Exact segment count and mapping | Unknown | Relationship between transmitted entries and physical sections is not mapped. |
| RGB vs RGBW interpretation | Unknown | Current experimental frame builder sends RGB triples. |
| Reliable continuous streaming | Not validated | More timing, stability, and recovery tests are required. |
| xLights DDP reception on local loopback | Verified at input layer | A 72-node × 4-channel test buffer received 288-byte pushed frames; active bursts were around 20 FPS. Sender attribution should still be reconfirmed with verbose source logging and output on/off toggling. |
| xLights DDP-to-H805A end-to-end operation | Not yet tested | Buffer-to-Govee mapping and live LAN output remain under development. |

### Tested environment

- Controller: Govee H805A
- BLE hardware: 3.06.01
- BLE software: 1.02.04
- Wi-Fi hardware: 1.04.01
- Wi-Fi software: 1.02.06
- Network: local LAN, Govee LAN control enabled
- Observed command destination: UDP 4003
- Observed status listener port: UDP 4002

Private IP addresses and device identifiers are deliberately not published.

## Repository layout

```text
GoveeXBridge/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── requirements.txt
├── pyproject.toml
├── config.example.json
├── goveexbridge/
│   ├── __init__.py
│   ├── ddp.py
│   ├── protocol.py
│   └── govee.py
├── tests/
│   ├── test_ddp.py
│   └── test_protocol.py
└── docs/
    ├── protocol-research.md
    ├── h805a-compatibility.md
    └── xlights-setup.md
```

## Quick start

Requires Python 3.10 or newer. The initial protocol and DDP modules use only the Python standard library.

```bash
git clone https://github.com/FlyGuyDave/GoveeXBridge.git
cd GoveeXBridge
python3 -m unittest discover -s tests -v
```

This initial foundation contains tested parsing and packet-building helpers only. It is not yet a production-ready live bridge.

## DDP input monitor

To monitor the current 72-node, four-channel xLights model without transmitting anything to Govee:

```bash
python3 -m goveexbridge.ddp_monitor --bind 127.0.0.1 --port 4048 --pixels 72 --channels-per-node 4
```

The monitor passively validates incoming DDP packets and reports pushed-frame activity. A local run has received 288-byte pushed frames for the 72 × 4-channel test buffer, with active bursts around 20 FPS. See [docs/ddp-input-test.md](docs/ddp-input-test.md) for observed results and the xLights setup checklist. The monitor does not control the lights.

## Safety

- Start with passive inspection and dry-run tests.
- Use Govee LAN control only on a trusted local network.
- Do not expose the Govee UDP control port to the public internet.
- Experimental Razer-mode commands may interrupt the current lighting effect.
- Keep the Govee app or another known-good recovery method available during hardware testing.
- Never publish private IP addresses, MAC addresses, API keys, tokens, or household network identifiers in test reports.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Hardware reports should include exact model and firmware details, test steps, observed behavior, and whether normal Govee app operation was restored.

## License

MIT. See [LICENSE](LICENSE).
