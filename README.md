# ZHA Coordinator Firmware

Home Assistant integration that reads the installed firmware version from the
active ZHA coordinator. For the SONOFF Dongle-LMG21, it also compares that
version against SONOFF's stable Zigbee coordinator catalog, shows available
firmware in **Settings → Updates**.

## Installation

Requires Home Assistant 2025.8.0 or newer and a configured ZHA integration.

[Open ZHA Coordinator Firmware in Marketplace or HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=jnstockley&repository=ha-zha-coordinator-firmware&category=integration)

### Home Assistant Marketplace (2026.11 and newer)

1. Go to **Settings → Marketplace** and select **Add from link**.
2. Enter `https://github.com/jnstockley/ha-zha-coordinator-firmware` and select
   **Add**. Connect GitHub if prompted. If asked for a type, select **Integration**.
3. Open **ZHA Coordinator Firmware**, select **Install**, and confirm. If Home
   Assistant prompts you to restart, restart it before continuing.

### HACS (Home Assistant 2025.8 through 2026.10)

1. Open **HACS** and select **Custom repositories** from the three-dot menu.
2. Enter `https://github.com/jnstockley/ha-zha-coordinator-firmware`, select
   **Integration**, and select **Add**.
3. Search for **ZHA Coordinator Firmware**, open it, and select **Download**.
4. Restart Home Assistant.

### Set up the integration

Complete the setup dialog if it opens after installation. Otherwise, go to
**Settings → Devices & services → Add integration** and choose
**ZHA Coordinator Firmware**. If you already have an entry, it upgrades in place.

Check the installed firmware at `sensor.zha_coordinator_firmware`. For a
SONOFF Dongle-LMG21, check `update.sonoff_lmg21_firmware` for firmware availability.

## Firmware updates

The integration reads the active ZHA gateway every 30 seconds. For an LMG21 it
fetches the stable coordinator catalog on startup and every 6 hours by
default. To change the interval, go to **Settings → Devices & services → ZHA
Coordinator Firmware → Configure** and enter the number of hours between
checks, with a minimum of 1 hour. If the catalog is unreachable or invalid,
the integration retries after 15 minutes. Both versions must be available
before an update is shown.
You can request a fresh catalog check from **Settings → Updates → Check for updates**.

Open **SONOFF LMG21 firmware** in **Settings → Updates** to see the installed
and available versions. Home Assistant lists it under **Not installable updates**
because the firmware is installed manually. Follow the **SONOFF Dongle Flasher**
link in the update details.

By default, a confirmed update also appears in **Repairs** on the main
**Settings** page. The repair links to SONOFF Dongle Flasher and clears after
the integration confirms the coordinator is up to date. To hide these entries,
turn off **Show firmware updates in Repairs** in the integration's **Configure**
dialog. The firmware card remains available in **Settings → Updates**.

Other ZHA coordinators with a readable dotted firmware version get the
diagnostic sensor only.

## Development

Requires Home Assistant 2025.8.0 or newer. Use Python 3.14 and a virtual
environment with `requirements-test.txt` installed.

```sh
python -m pytest -q
ruff check custom_components tests
ruff format --check custom_components tests
python -m compileall -q custom_components tests
```

The tests simulate the ZHA gateway and the remote catalog.
