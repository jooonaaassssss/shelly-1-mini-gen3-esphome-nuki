#!/usr/bin/env python3
"""Back up a Shelly Gen2/Gen3/Gen4 device over its local RPC API, read only.

Saves device info, configuration, status, schedules, webhooks, KVS and every
script's code as files, so that you know what the device did before you
replace its firmware.

Only GET requests to read-only methods are sent; nothing on the device changes.
Devices with a web password are not supported: remove the password for the
backup or extend this script.

Usage:
    python3 tools/shelly_backup.py <device IP> backup/
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

READ_ONLY_METHODS = [
    ("Shelly.GetDeviceInfo", {"ident": "true"}),
    ("Shelly.GetConfig", {}),
    ("Shelly.GetStatus", {}),
    ("Shelly.GetComponents", {}),
    ("Shelly.ListMethods", {}),
    ("Sys.GetConfig", {}),
    ("Sys.GetStatus", {}),
    ("WiFi.GetConfig", {}),
    ("WiFi.GetStatus", {}),
    ("Input.GetConfig", {"id": "0"}),
    ("Input.GetStatus", {"id": "0"}),
    ("Switch.GetConfig", {"id": "0"}),
    ("Switch.GetStatus", {"id": "0"}),
    ("BLE.GetConfig", {}),
    ("Cloud.GetConfig", {}),
    ("MQTT.GetConfig", {}),
    ("Schedule.List", {}),
    ("Webhook.List", {}),
    ("KVS.GetMany", {}),
    ("Script.List", {}),
]


def rpc(host, method, params):
    query = urllib.parse.urlencode(params)
    url = f"http://{host}/rpc/{method}" + (f"?{query}" if query else "")
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.load(response)


def script_code(host, script_id):
    code, offset = "", 0
    while True:
        part = rpc(host, "Script.GetCode", {"id": script_id, "offset": offset, "len": 2048})
        code += part["data"]
        offset += len(part["data"])
        if part.get("left", 0) <= 0:
            return code


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    host, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    for method, params in READ_ONLY_METHODS:
        name = method + (f"-{params['id']}" if "id" in params else "")
        try:
            data = rpc(host, method, params)
        except urllib.error.HTTPError as err:
            if err.code == 401:
                sys.exit("The device has a password; remove it for the backup.")
            print(f"skip {method}: HTTP {err.code}")
            continue
        (out / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"saved {name}.json")

    scripts = json.loads((out / "Script.List.json").read_text()).get("scripts", [])
    for script in scripts:
        sid = script["id"]
        (out / f"Script-{sid}.js").write_text(script_code(host, sid))
        print(f"saved Script-{sid}.js ({script.get('name')})")

    print(f"\nBackup in {out}. It contains your network details: keep it private.")


if __name__ == "__main__":
    main()
