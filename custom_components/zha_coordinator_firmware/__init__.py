"""Expose coordinator firmware and supported updates in Home Assistant."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import FirmwareConfigEntry, FirmwareCoordinator

PLATFORMS = [Platform.SENSOR, Platform.UPDATE]


async def async_setup_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Set up the firmware entities from a config entry."""
    coordinator = FirmwareCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Unload the firmware entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
