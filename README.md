# ZHA Coordinator Firmware

Home Assistant integration that reads the installed firmware version from the
active ZHA coordinator. For the SONOFF Dongle-LMG21, it also compares that
version against SONOFF's stable Zigbee coordinator catalog, shows available
firmware in **Settings → Updates**, and can post an in-app notification.

## Install or upgrade

1. Copy `custom_components/zha_coordinator_firmware` into your Home Assistant
   configuration directory under `custom_components`. For an upgrade, replace
   the old directory with this version.
2. If you previously installed the separate firmware alert YAML, remove
   `sonoff_lmg21_firmware.yaml` from your configured packages directory. Keep
   any package include and unrelated YAML. A copy outside the packages
   directory is enough to keep it for reference.
3. Check your configuration and restart Home Assistant. If the integration is
   new, go to **Settings → Devices & services → Add integration** and choose
   **ZHA Coordinator Firmware**. Existing entries upgrade in place.
4. Check the version at `sensor.zha_coordinator_firmware` and the LMG21 update
   at `update.sonoff_lmg21_firmware`. Remove any old unavailable YAML update
   entity from the entity registry if it remains after the restart.

## Updates and notifications

The integration reads the active ZHA gateway every 30 seconds. For an LMG21 it
fetches the stable coordinator catalog on startup and after 24 hours, and
retries after 15 minutes if the catalog is unreachable or invalid. Both
versions must be available before an update is shown.
You can request a fresh catalog check from **Settings → Updates → Check for updates**.

In-app notifications are enabled by default. Use **Configure** on the
integration page to turn them off. To send a Companion App push notification,
create a Home Assistant automation that triggers when
`update.sonoff_lmg21_firmware` turns `on`. To notify again when a newer release
appears while an update is already pending, also watch its `latest_version`
attribute and check that the entity is `on`.

Open the update's manufacturer link and use **SONOFF Dongle Flasher** to
apply firmware. The integration does not flash firmware or access the serial
device directly. Other ZHA coordinators with a readable dotted firmware
version get the diagnostic sensor only.

## Development

Targets Home Assistant 2026.12. Use Python 3.14 and a virtual environment with
`requirements-test.txt` installed.

```sh
python -m pytest -q
ruff check custom_components tests
ruff format --check custom_components tests
python -m compileall -q custom_components tests
```

The source includes HACS metadata for publishing as a custom repository. The
tests simulate the ZHA gateway and the remote catalog.
