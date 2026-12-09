# Home Assistant: replacing the Shelly without breaking automations

[← README](../README.md)

Typical setup before: the Shelly integration gives `switch.<name>` (the relay),
a "Switch as X" helper turns it into `light.<name>`, and the wall switch is
`event.<name>_input` (or a localised name) with event types such as
`single_push` and `long_push`. Automations, groups and dashboards use the light
and the event entity.

The ESPHome config here provides the same two things: a `light` and an `event`
with `single_push` and `long_push`. If the new entities get the **old entity
IDs**, automations keep working unchanged.

## Order that worked

1. **Before flashing:** list everything that uses the light, the switch and the
   event entity (automations, scripts, scenes, groups, dashboards — including
   strategy dashboards that pick entities by area —, HomeKit Bridge, voice
   assistants, Bluetooth: the Shelly may be a Bluetooth scanner).
2. **After flashing:** add the ESPHome device (Settings → Devices & services;
   it is usually discovered). Leave "allow the device to perform Home Assistant
   actions" off. The old Shelly device stays, now unavailable, and the new
   entities get IDs with `_2`.
3. **Test** light, short press, long press and a restart while the light is on
   (it must come back off).
4. **Save** the configuration of every consumer, then **delete the old Shelly
   config entry**. On Home Assistant 2026.12 this also removed the old device,
   all its entities, the "Switch as X" helper and the Bluetooth scanner entry.
5. **Rename** the `_2` entity IDs to the old IDs (light, event, restart button).
   Check that no old entry is left in the entity registry first.
6. **Check:** every automation and group points to existing entities, none is
   `unavailable`, the system log is clean, then test live again (also what the
   long press switches).

## Good to know

- **Recorder:** the few minutes of history under the `_2` IDs are not merged;
  the old history stays under the old ID.
- **HomeKit Bridge:** it maps accessories by unique ID, so the light comes back
  as a **new accessory**. Note room, scenes and automations in the Home app
  before, and assign them again.
- **Groups made in the UI** store entity IDs; because the ID is the same again,
  the group keeps working.
- **Update entity:** compiling with the ESPHome CLI on a PC creates no update
  entity in Home Assistant, so a nightly "install all updates" automation can
  never reflash the device. The ESPHome Device Builder app would create one.
- **Restore mode:** the light is `ALWAYS_OFF` after a power cut or reboot.
  Shelly's default was to restore the last state; change `restore_mode` if you
  want that.
- **No reboot when Home Assistant is gone:** `api: reboot_timeout: 0s`, so a
  Home Assistant restart never switches the light off.
