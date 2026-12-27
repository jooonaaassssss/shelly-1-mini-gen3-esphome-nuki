# Stage 2: Nuki Smart Lock bridge

[← README](../README.md)

`shelly-1-mini-gen3-nuki.yaml` adds a Bluetooth bridge for a Nuki Smart Lock
of the **1st–4th generation** to the Shelly. It goes on with a normal ESPHome
OTA once stage 1 runs; if it fails, flash stage 1 again and the light works as
before.

## Lock and unlock only

- The `nuki_lock` entity is `internal: true`, so Home Assistant does not see it.
- Home Assistant gets a **template lock with `lock_action` and `unlock_action`
  only**. Without `open_action` it has no "open" feature, so nothing in Home
  Assistant can pull the latch through it.
- `unlock` is a plain unlock (`LockAction::Unlock` in `nuki_lock`); only
  `lock.open` would send `Unlatch`, and that path does not exist here.
- Also check that **Auto Unlatch** is off in the Nuki app: with it on, the lock
  pulls the latch itself when it unlocks.
- No services are exposed (`custom_services` off), so Lock 'n' Go and keypad
  actions are not available either.

## Version

Pinned to a commit of a
[fork](https://github.com/jooonaaassssss/ESPHome_nuki_lock) of
ESPHome_nuki_lock: `main` at `4dc6ae9` (after v0.0.7, including the fix of
PR #121) plus five commits:

- **Fix:** after a lock action, a status request that the advertisement had
  triggered during the action went out on the same connection and timed out
  after 10 s. It is dropped now; the lock has already pushed its state.
- Failing requests are repeated after 1 s, growing to 60 s, instead of every
  second forever.
- `override_scan_parameters: false` keeps your own scan settings.
- `set_polling_paused()` keeps the component quiet while Wi-Fi is down.
- A counter of received advertisements.

The pairing survived the update from `632f536`.

The reads the bridge does not need are rare: authorization list once a week,
settings and battery report once a day. As a bridge the lock announces every
state change in its Bluetooth advertisement, and the battery level comes with
every status.

## Wi-Fi and Bluetooth share one radio

The component scans 100 % of the time by default, and every connection attempt
to the lock gives Bluetooth priority. This configuration leaves Wi-Fi more room.
It did **not** end the long Wi-Fi outages of this unit; those stopped after a
change of the ESP-IDF version, see [wifi-outages.md](wifi-outages.md).

- passive scan with a 40 ms window every 160 ms (25 %)
- no scan and no new status or settings requests while Wi-Fi is down; lock
  actions still run, and the state is read again afterwards
- the fallback access point opens after 5 minutes instead of 90 seconds,
  because ESPHome reconnects less actively while it is up
- **Last Wi-Fi drop** shows time, reason, signal and failed attempts, also after
  a reboot; **Reset reason** shows whether the device restarted
- **Nuki beacons per minute** shows whether the lock is heard: 9–18 here at
  −71 to −84 dBm. It must not stay at 0 while Wi-Fi is up.

To test it, enable and press **Reconnect Wi-Fi**: the unit was back within 8
seconds, without a reboot.

## Memory

The ESP32-C3 has no PSRAM, and the component warns that Bluetooth, Wi-Fi and
an encrypted API need a lot of RAM. Measured on this unit (debug component):

| | Free heap | Largest free block |
| --- | --- | --- |
| Stage 1 (no Bluetooth) | about 215 kB | 114 kB |
| Stage 2, paired | about 110–115 kB | 63–98 kB |

Static RAM went from 33 % to 44 %. `esp32_ble: max_connections: 1` keeps only
one Bluetooth connection slot. Watch these two sensors for a day after
pairing: a steady fall would mean a leak.

## Pairing as a bridge

A lock can have **only one bridge**. Pair a lock that has no Nuki Bridge (or
use `pairing_as_app: true` with the drawbacks described in the component's
README).

1. Choose `nuki_id` before pairing: the Nuki app shows the bridge under it.
   It must not be `nuki_lock` (that is the component's own name).
2. Put the PIN in `secrets.yaml` **without leading zeros** (0548 → 548). For a
   1st–4th generation lock it is not needed to pair, only for settings and
   logs.
3. In the Nuki app, enable **Bluetooth pairing** (Settings → Features &
   Configuration → Button and LED) and check that Auto Unlatch is off.
4. At the lock, **hold the button until the LED ring stays on**.
5. Right after that, turn on **Nuki pairing mode** in Home Assistant. When it
   works, pairing mode turns itself off and **Nuki paired** turns on. The
   pairing is stored on the ESP and survived two later OTAs here.
6. Disable the pairing-mode entity in Home Assistant afterwards.

Pairing was done here with the active scan of the first version. If it fails
with the passive scan, set `active: true` in `esp32_ble_tracker:` for it.

Then test lock and unlock while you are at the door. A Bluetooth signal of
about −68 dBm (lock a few metres from the wall box) was plenty.

## Using it in Home Assistant

- Treat it like any lock: no automation should unlock it blindly, and think
  about whether it belongs in the HomeKit Bridge (Siri and Home automations can
  unlock locks there).
- If the Shelly is offline or the lock out of reach, the lock becomes
  `unavailable` or `unknown`. Monitor **Nuki connected** and **Nuki battery
  critical**.
