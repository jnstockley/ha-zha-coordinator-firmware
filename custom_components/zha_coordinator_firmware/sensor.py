"""Expose the firmware version already reported to ZHA."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME
from .coordinator import FirmwareConfigEntry, FirmwareCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FirmwareConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Register the installed firmware sensor."""
    async_add_entities([ZHACoordinatorFirmwareSensor(entry.runtime_data)])


class ZHACoordinatorFirmwareSensor(
    CoordinatorEntity[FirmwareCoordinator], SensorEntity
):
    """Expose the installed coordinator firmware as a diagnostic entity."""

    entity_id = f"sensor.{DOMAIN}"
    _attr_name = NAME
    _attr_unique_id = DOMAIN
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:memory"

    @property
    def available(self) -> bool:
        """An unsupported version or absent radio has no readable state."""
        return super().available and self.native_value is not None

    @property
    def native_value(self) -> str | None:
        """Return the version already known to ZHA."""
        return self.coordinator.data.installed
