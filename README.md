# Shelly 1 Mini Gen3 → ESPHome, with a Nuki Smart Lock bridge

ESPHome configuration for the **Shelly 1 Mini Gen3** (`S3SW-001X8EU`, ESP32-C3),
flashed **over the network** from Shelly's stock firmware 2.2.0 with
[free-shelly-ota](https://github.com/oxynatOr/free-shelly-ota), without
opening the device or soldering. A second stage turns the same Shelly into a
Bluetooth **bridge for a Nuki Smart Lock** (1st–4th generation) with
[ESPHome_nuki_lock](https://github.com/uriyacovy/ESPHome_nuki_lock):
**lock and unlock only, no "open"**.

> [!WARNING]
> **Third-party firmware, experimental path.** Installing ESPHome voids the
> warranty. The OTA package replaces Shelly's bootloader: if something goes
> wrong, only a serial (UART) connection brings the device back, and on the
> Mini that means taking it out of the wall box. Once ESPHome runs there is no
> sure way back to Shelly's firmware over the network. Everything here was
> tested on **one** unit; read [docs/flashing.md](docs/flashing.md) completely
> before you start. You assume all responsibility.

## What you get

| Stage | File | Contents |
| --- | --- | --- |
| 1 | [`esphome/shelly-1-mini-gen3.yaml`](esphome/shelly-1-mini-gen3.yaml) | Light on the relay (always **off** after a power cut), wall switch: short press toggles **locally** (also without Home Assistant or Wi-Fi), long press (≥ 1 s) is an `event` (`long_push`) for Home Assistant, status LED, Wi-Fi with fallback access point and captive portal, encrypted API and OTA, diagnostics (Wi-Fi signal, uptime, free heap, device temperature, reset reason, last Wi-Fi drop and why). No Bluetooth. |
| 2 | [`esphome/shelly-1-mini-gen3-nuki.yaml`](esphome/shelly-1-mini-gen3-nuki.yaml) | Stage 1 plus a Nuki bridge. Home Assistant gets a **template lock without `open_action`**; the `nuki_lock` entity itself is `internal`. Plus: connected, paired, battery critical, battery level, Bluetooth signal, received beacons per minute, pairing-mode switch. Bluetooth takes 25 % of the radio time instead of 100 % and [pauses while Wi-Fi is down](docs/nuki.md#wi-fi-and-bluetooth-share-one-radio). |

The event types `single_push` and `long_push` and the light as a `light`
entity let you replace a Shelly that was used through the Shelly integration
(and a "Switch as X" helper) **without touching your automations**; see
[docs/home-assistant.md](docs/home-assistant.md).

## How it was done

Two stages, so that a failing Bluetooth stage never costs the light:

1. **Back up** the Shelly's settings and scripts over its local RPC API, read
   only ([`tools/shelly_backup.py`](tools/shelly_backup.py)).
2. **Stage 1 over Shelly's OTA** with free-shelly-ota: `fetch`, `build`,
   `send --dry-run`, `send`. Then **disconnect the device from mains for 30 s**.
   → [docs/flashing.md](docs/flashing.md)
3. **Add it to Home Assistant** next to the old Shelly device, test, then move
   the entity IDs over. → [docs/home-assistant.md](docs/home-assistant.md)
4. **Stage 2 with a normal ESPHome OTA**, then pair the lock as a bridge.
   → [docs/nuki.md](docs/nuki.md)

## Tested with

One unit, December 2026:

| Part | Version |
| --- | --- |
| Shelly 1 Mini Gen3 | `S3SW-001X8EU`, stock firmware **2.2.0** (`20261109-150253/2.2.0-g7968dca`) |
| free-shelly-ota | `main` at `b5b603a` (2026-12-07), profile `Mini1G3` revision 4, 2.2.0 layout. The release 0.8.0 does not have the 2.2.0 layout of this device yet. |
| ESPHome | 2026.11.3 (CLI on the PC, not the Home Assistant app) with **ESP-IDF 5.5.4** instead of the default 5.5.6 ([why](docs/wifi-outages.md)). ESPHome 2026.12 uses ESP-IDF 6.1 and is not tested here. |
| ESPHome_nuki_lock | [fork](https://github.com/jooonaaassssss/ESPHome_nuki_lock) of `main` at `4dc6ae9` (2026-12-09) with five changes ([why](docs/nuki.md#version)) |
| Nuki | Smart Lock 2.0, firmware 2.15.3, paired as bridge |
| Home Assistant | 2026.12 |

Results in short: the update went to slot 0, ESPHome came up on Wi-Fi right
away, the relay, wall switch and LED work, three later ESPHome OTAs worked, and
Bluetooth with the Nuki bridge runs on the ESP32-C3 without PSRAM (about
110 kB heap free). Details and numbers are in the docs.

**Wi-Fi outages:** with ESP-IDF 5.5.6 the unit lost Wi-Fi for up to an hour,
several times a day. With 5.5.4 there was no outage in the first three days. What
was tried and what is still open: [docs/wifi-outages.md](docs/wifi-outages.md).

## Quick start

```bash
cd esphome
cp secrets.yaml.example secrets.yaml   # fill in your own values
esphome config shelly-1-mini-gen3.yaml
esphome compile shelly-1-mini-gen3.yaml
```

Then follow [docs/flashing.md](docs/flashing.md). Change `name` and
`friendly_name` under `substitutions:` first; the name becomes the hostname and
the prefix of the entity IDs.

## Credits and licences

- [free-shelly-ota](https://github.com/oxynatOr/free-shelly-ota) (Apache-2.0)
  did all the hard work of getting ESPHome onto the device over the network;
  the partition table in `esphome/partitions/` comes from it.
- [ESPHome_nuki_lock](https://github.com/uriyacovy/ESPHome_nuki_lock) (MIT)
  provides the Nuki bridge; this repository uses a
  [fork](https://github.com/jooonaaassssss/ESPHome_nuki_lock) with small changes.
- Pins from free-shelly-ota's device page and
  [devices.esphome.io](https://devices.esphome.io/devices/shelly-1-mini-gen3/).

The configuration and documentation in this repository are under the
[MIT licence](LICENSE). `esphome/partitions/Mini1G3-stock-2.2.0.csv` is under
the Apache License 2.0, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Not affiliated with Shelly, Nuki, ESPHome or Espressif. All names are
trademarks of their owners.
