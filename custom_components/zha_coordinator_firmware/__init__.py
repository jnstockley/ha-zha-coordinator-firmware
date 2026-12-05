"""Expose coordinator firmware and supported updates in Home Assistant."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback

from .const import CONF_SHOW_REPAIRS, DEFAULT_SHOW_REPAIRS
from .coordinator import FirmwareConfigEntry, FirmwareCoordinator
from .repair_issues import async_clear_firmware_repairs, async_update_firmware_repair

PLATFORMS = [Platform.SENSOR, Platform.UPDATE]


async def async_setup_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Set up the firmware entities from a config entry."""
    coordinator = FirmwareCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    if not entry.options.get(CONF_SHOW_REPAIRS, DEFAULT_SHOW_REPAIRS):
        async_clear_firmware_repairs(hass)
        return True

    @callback
    def _update_repair() -> None:
        async_update_firmware_repair(hass, coordinator.data)

    entry.async_on_unload(coordinator.async_add_listener(_update_repair))
    _update_repair()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Unload the firmware entities."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    if entry.disabled_by is not None:
        async_clear_firmware_repairs(hass)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> None:
    """Clear the firmware Repairs entry after removing the integration."""
    async_clear_firmware_repairs(hass)
