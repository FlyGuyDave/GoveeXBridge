# Contributing

Thanks for helping investigate Govee-to-xLights integration.

This project values reproducible hardware observations over assumptions. A result from one model or firmware must not be presented as universal Govee behavior.

## Hardware reports

When reporting a test, include:

- Exact product model (not only the marketing family name).
- Firmware versions, where available.
- Whether LAN control was enabled.
- The command or test procedure used.
- Whether the controller was armed before streaming.
- Frame format, segment count, and stream rate, if known.
- What the physical lights did.
- Whether normal Govee app operation was restored afterward.

Do not publish private IP addresses, MAC addresses, API keys, tokens, or other network identifiers.

## Development

- Use Python 3.10 or newer.
- Keep the core package standard-library-only unless a dependency is justified.
- Add or update unit tests for protocol and parsing changes.
- Keep hardware-specific behavior behind explicit model profiles or capabilities.
- Label unverified protocol assumptions clearly.
- Never silently change known-good standard Govee commands.

Run the test suite:

~~~bash
python3 -m unittest discover -s tests -v
~~~

## Pull requests

Describe the behavior changed, how it was tested, the hardware used, and any limitations that remain.
