# H805A diagnostic tool (v0.2)

The diagnostic runner is intended for controlled, repeatable experiments with the candidate B1/B0 Razer command path.

## Safety behavior

- It is **dry-run by default**. Without `--live`, it prints the target, planned RGB entries, exact B1/B0 frame bytes, and frame count; it sends no packets.
- `--live` is required before any UDP transmission. A target IP is also required.
- A normal live test sends B1 arm, waits, repeats one B0 frame at the selected rate, and attempts B1 disarm in a `finally` block.
- `--disarm-only --live` sends only the B1 disarm frame.
- Arming Razer mode interrupted the active lighting effect in the observed H805A test. Keep a known-good Govee app recovery path available.
- If disarm cannot be sent, use the Govee app to restore normal operation.

## First run: inspect without transmitting

```bash
python3 -m goveexbridge.diagnostics
```

A useful local dry-run pattern:

```bash
python3 -m goveexbridge.diagnostics --entries 6 --pattern alternating --color red --color2 blue
```

The default of six entries mirrors the six segments shown in the app configuration, but this is only a convenient test input. **It does not establish that B0 entries map one-to-one to the six app segments, or to the 72 physical light units.**

## Live test syntax

After selecting the controller IP and confirming that an interruption is acceptable:

```bash
python3 -m goveexbridge.diagnostics --ip CONTROLLER_IP --entries 6 --pattern solid --color red --fps 5 --duration 3 --live
```

For a two-color pattern:

```bash
python3 -m goveexbridge.diagnostics --ip CONTROLLER_IP --entries 6 --pattern alternating --color green --color2 blue --fps 5 --duration 3 --live
```

Recovery-only command:

```bash
python3 -m goveexbridge.diagnostics --ip CONTROLLER_IP --disarm-only --live
```

## Pattern definitions

- `solid`: repeats one RGB triplet across all B0 entries.
- `alternating`: alternates the primary and secondary RGB triplets.
- `rainbow`: cycles through red, yellow, green, cyan, blue, and magenta.

Colors may be names from the built-in palette or six-digit RGB hex values such as `#12A0FF`. The frame builder still emits **RGB triples only**; this tool does not test a dedicated white channel.

## Conservative limits

- B0 entries: 1-255.
- Frame rate: 0.2-30 FPS; default 5 FPS.
- Duration: 0.2-30 seconds; default 3 seconds.
- Arm delay: 0-10 seconds; default 1 second.

Keep the first physical tests short and change one variable at a time. Record the exact command, frame bytes, firmware, physical result, and recovery behavior. B0 semantics and H805A zone mapping remain experimental.
