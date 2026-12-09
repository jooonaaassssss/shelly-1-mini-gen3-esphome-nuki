# Flashing stage 1 over the network

[← README](../README.md)

This is the path that worked on one Shelly 1 Mini Gen3 on stock firmware 2.2.0.
The authoritative instructions are free-shelly-ota's own
[device page](https://github.com/oxynatOr/free-shelly-ota/blob/main/docs/devices/Mini1G3.md)
and [commands](https://github.com/oxynatOr/free-shelly-ota/blob/main/docs/commands.md):
read them first, and stop if they say something different from this page.

## Before you start

- [ ] **Shelly firmware 2.2.0.** The config here uses the 2.2.0 flash layout
      (`Mini1G3-stock-2.2.0.csv`, app slots of `0x300000`). On older firmware
      use free-shelly-ota's `Mini1G3-stock.csv` instead. `send` refuses a
      2.2.0-layout package on older firmware; do not `--force` it.
- [ ] **No firmware update in between.** Check the device's schedules
      (`Schedule.List`): Shelly often has jobs that run `Shelly.Update` every
      night. Disable them (`Schedule.Update` with `"enable": false`) so the
      firmware, and maybe its flash layout, does not change under you.
- [ ] **Back up** the settings and scripts:
      `python3 tools/shelly_backup.py <device IP> backup/` (read only). Note
      the input mode, `initial_state` of the switch and what the scripts do.
      There is **no flash dump over OTA**; that needs UART.
- [ ] **Network.** The Shelly downloads the package from your PC: it must
      reach the PC on **TCP 8000**, and the PC must receive **UDP 9514** from it
      (device log; without it the target slot cannot be checked). Mind VLAN or
      IoT firewall rules and the PC's firewall. If the PC has more than one
      network interface, pass `--host <PC address>`.
- [ ] **Password.** If the Shelly's web UI has a password, give `send`
      `--user admin --password …` or remove the password for the flash.
- [ ] **Wi-Fi details right.** The package wipes the Shelly's settings (NVS),
      including Wi-Fi. ESPHome must join your Wi-Fi with the values in
      `secrets.yaml`; otherwise it opens its fallback access point.
- [ ] **Power stays on** during the update. Have time to power-cycle the
      circuit afterwards (breaker off for 30 s).

## Steps

```bash
git clone https://github.com/oxynatOr/free-shelly-ota
cd free-shelly-ota
git checkout b5b603a        # the commit used here, or a newer one you checked
pip install -r requirements.txt
```

1. **Compile** stage 1 (from this repository's `esphome/` folder):

   ```bash
   esphome compile shelly-1-mini-gen3.yaml
   ```

   The two files free-shelly-ota needs are in
   `.esphome/build/<name>/build/`: `firmware.ota.bin` and
   `firmware.factory.bin`.

2. **Fetch** the official package. Check that its version and build ID match
   the device (`manifest.json` inside the ZIP against `Shelly.GetDeviceInfo`):

   ```bash
   python ota.py fetch Mini1G3 --insecure --from-version 2.2.0
   ```

3. **Build** the package. `build` checks the partition table and warns that
   the ZIP contains your Wi-Fi password in plain text: keep it private and
   delete it afterwards.

   ```bash
   python ota.py build Mini1G3 <build>/firmware.ota.bin \
     --esphome-factory <build>/firmware.factory.bin \
     --esphome-yaml shelly-1-mini-gen3.yaml
   ```

4. **Dry run.** Nothing is sent. It must show the model, firmware 2.2.0,
   **`Update target slot: 0`** and that the device can reach the PC:

   ```bash
   python ota.py send Mini1G3 out/<package>.zip --ip <device IP> --host <PC IP> --dry-run
   ```

   Slot 1, an unreachable PC or anything unexpected: stop. On a slot-1 device
   free-shelly-ota's answer is `restore Mini1G3` first (see its docs).
   `Shelly.GetDeviceInfo` reported `slot: 1` here while the update target was
   slot 0, so only trust the dry run.

5. **Send** and watch the log until the device confirms the update:

   ```bash
   python ota.py send Mini1G3 out/<package>.zip --ip <device IP> --host <PC IP> \
     --watch 180 --log-file=logs/send.log
   ```

   Seen here, in this order: `The installer writes to slot 0`, the bootloader
   is replaced (`current 010002ff, minimum 010009ff`), progress to 100 %, a note
   about refused eFuse writes (`FW signatures: want 07, got 00`; harmless, see
   free-shelly-ota), then `Done: update installed`.

6. **Power cycle:** breaker off for **30 seconds**, then on. ESPHome was already
   on Wi-Fi before that, but on the one other report of this layout the relay
   only switched after a power cycle, so do it before you test the relay.

7. **Check:** the device answers on the ESPHome API (port 6053), the log shows
   `Connected: YES` on your Wi-Fi, the fallback access point is not active,
   and the app runs from `app_0`. Then add it to Home Assistant.

Later updates are normal ESPHome OTAs (`esphome upload … --device <IP>`); the
OTA is encrypted with the API key. Three of them worked on this unit.

## Clean up

Delete the built package ZIP and the logs: they contain your Wi-Fi credentials.
