"""Expose coordinator firmware and supported updates in Home Assistant."""

from homeassistant.components import persistent_notification
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import NOTIFICATION_ID
from .coordinator import FirmwareConfigEntry, FirmwareCoordinator

PLATFORMS = [Platform.SENSOR, Platform.UPDATE]


async def async_setup_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Set up the firmware entities from a config entry."""
    coordinator = FirmwareCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(
        coordinator.async_add_listener(coordinator.async_update_notification)
    )
    coordinator.async_update_notification()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FirmwareConfigEntry) -> bool:
    """Unload the firmware entities and clear their notification."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    persistent_notification.async_dismiss(hass, NOTIFICATION_ID)
    return True
