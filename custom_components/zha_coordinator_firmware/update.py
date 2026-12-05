"""Show available SONOFF LMG21 firmware in Home Assistant Updates."""

from homeassistant.components.update import UpdateDeviceClass, UpdateEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .catalog import version_key
from .const import FLASHER_URL
from .coordinator import FirmwareConfigEntry, FirmwareCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FirmwareConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add the update entity when the active coordinator is identified."""
    coordinator = entry.runtime_data
    added = False

    @callback
    def _add_supported_update_entity() -> None:
        nonlocal added
        if not added and coordinator.data.is_lmg21:
            added = True
            async_add_entities([SonoffLMG21FirmwareUpdate(coordinator)])

    _add_supported_update_entity()
    if not added:
        entry.async_on_unload(
            coordinator.async_add_listener(_add_supported_update_entity)
        )


class SonoffLMG21FirmwareUpdate(CoordinatorEntity[FirmwareCoordinator], UpdateEntity):
    """Report available firmware and link to the manufacturer's flasher."""

    entity_id = "update.sonoff_lmg21_firmware"
    _attr_name = "SONOFF LMG21 firmware"
    _attr_unique_id = "sonoff_lmg21_firmware"
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_release_url = FLASHER_URL
    _attr_release_summary = f"Use [SONOFF Dongle Flasher]({FLASHER_URL}) to install the coordinator firmware."

    @property
    def available(self) -> bool:
        """Only offer updates with both versions for the recognized coordinator."""
        return (
            super().available
            and self.coordinator.data.is_lmg21
            and self.installed_version is not None
            and self.latest_version is not None
        )

    @property
    def installed_version(self) -> str | None:
        """Return the running firmware version."""
        return self.coordinator.data.installed

    @property
    def latest_version(self) -> str | None:
        """Return the latest stable coordinator firmware."""
        return self.coordinator.data.latest

    def version_is_newer(self, latest_version: str, installed_version: str) -> bool:
        """Compare the normalized numeric firmware versions."""
        return version_key(latest_version) > version_key(installed_version)

    async def async_update(self) -> None:
        """Run a fresh catalog check when requested from Home Assistant."""
        if self.enabled:
            await self.coordinator.async_request_catalog_refresh()
