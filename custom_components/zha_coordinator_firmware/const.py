"""Constants for ZHA Coordinator Firmware."""

DOMAIN = "zha_coordinator_firmware"
NAME = "ZHA Coordinator Firmware"
CONF_CHECK_INTERVAL_HOURS = "check_interval_hours"
DEFAULT_CHECK_INTERVAL_HOURS = 6
CONF_SHOW_REPAIRS = "show_repairs"
DEFAULT_SHOW_REPAIRS = True
FLASHER_URL = (
    "https://dongle.sonoff.tech/guide/dongle-lmg21/how_to_upgrade_zigbee_firmware/"
)
CATALOG_URL = (
    "https://raw.githubusercontent.com/iHost-Open-Source-Project/"
    "hassio-ihost-sonoff-dongle-flasher/main/firmware-build/FIRMWARE_LIST.json"
)
