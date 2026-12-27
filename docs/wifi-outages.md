# Wi-Fi outages and the ESP-IDF version

[← README](../README.md)

**In short:** with ESP-IDF 5.5.6 this unit lost Wi-Fi for minutes up to about an
hour. Since the change to **5.5.4** it has had no outage (three days, as of
2026-12-27). The version is the most likely cause, but that is not proven.

## What happened

- The connection ended with `BEACON_TIMEOUT`, and the device could not reconnect.
- During an outage its scans rarely showed its own access point, about half a
  metre away. Other access points on other channels stayed visible all the time:

  | Outage | Own access point seen | Others seen |
  | --- | --- | --- |
  | 34 min | 10 of 248 scans | 248 of 248 |
  | 41 min | 54 of 217 scans | 217 of 217 |
  | 58 min | 7 of 370 scans | 370 of 370 |

- Seven outages in the last 20 hours with 5.5.6, none since.
- An identical Shelly next to it with Shelly's firmware 2.2.2, on the same access
  point, had no such problem.

## Why 5.5.4

Shelly's firmware 2.2.2 is built on ESP-IDF 5.5.4. Its Wi-Fi radio library
(`libphy`) is identical to the one in 5.5.4; ESP-IDF 5.5.5 and 5.5.6 contain a
newer one.

| | 5.5.4 | 5.5.5 / 5.5.6 |
| --- | --- | --- |
| libphy | `d493f299` (2025-08-25) | `8bd8c6fc` (2026-04-13) |

## What did not help

- less Bluetooth scanning, and turning Bluetooth off during an outage
- 10 dBm instead of 20 dBm transmit power
- another Wi-Fi channel
- allowing only one access point (`bssid`)
- `CONFIG_ESP_PHY_ENABLE_USB: n` and `CONFIG_ESP_PHY_RF_CAL_FULL: y`

The unit itself still runs with the 10 dBm, the fixed `bssid` and the two
`CONFIG_ESP_PHY_` options. This repository leaves them out, so exactly this
combination has not run for days yet.

## What is still open

- The access point changed its channel, and may have received an update, in the
  night before the change to 5.5.4.
- Nobody has gone back to 5.5.6 to see whether the outages return.
- The measured signal still jumps between about −34 and −51 dBm with 5.5.4, so far
  without an outage.

## Updating ESPHome

`version: 5.5.4` is tested with ESPHome 2026.11.3. The warning that this is not the
recommended version is expected. ESPHome 2026.12 moves to ESP-IDF 6.1, which has
another Wi-Fi library. If you try it, watch **Last Wi-Fi drop** and **Reset
reason** for a few days.
