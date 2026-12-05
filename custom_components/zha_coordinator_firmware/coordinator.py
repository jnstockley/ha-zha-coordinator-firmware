"""Read ZHA state and cache the SONOFF firmware catalog."""

import logging
import re
from dataclasses import dataclass
from datetime import timedelta
from time import monotonic

from aiohttp import ClientError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .catalog import latest_lmg21_version, normalize_version
from .const import (
    CATALOG_URL,
    CONF_CHECK_INTERVAL_HOURS,
    DEFAULT_CHECK_INTERVAL_HOURS,
    NAME,
)

_LOGGER = logging.getLogger(__name__)
_LMG21_MODELS = {
    "donglelmg21",
    "sonoffdonglelmg21",
    "donglelitemg21",
    "sonoffdonglelitemg21",
    "lmg21",
    "sonofflmg21",
}
_GENERIC_MODELS = {"", "unknown", "ezsp", "emberznet", "efr32mg21", "mg21"}
_RETRY_INTERVAL = 900


@dataclass(frozen=True, slots=True)
class FirmwareStatus:
    """Installed firmware and, for supported hardware, the latest release."""

    installed: str | None = None
    latest: str | None = None
    is_lmg21: bool = False


@callback
def _read_radio(hass: HomeAssistant) -> FirmwareStatus:
    """Read the active coordinator from memory without opening the serial port."""
    from homeassistant.components.zha.helpers import get_zha_gateway

    try:
        node = get_zha_gateway(hass).state.node_info
    except ValueError:
        return FirmwareStatus()

    model = _normalize_model(node.model)
    if model in _GENERIC_MODELS:
        device = dr.async_get(hass).async_get_device(
            identifiers={("zha", str(node.ieee))}
        )
        model = _normalize_model(device.model if device else None)
    return FirmwareStatus(
        installed=normalize_version(node.version), is_lmg21=model in _LMG21_MODELS
    )


def _normalize_model(model: str | None) -> str:
    """Normalize model names from the radio and the device registry."""
    return re.sub(r"[^a-z0-9]", "", (model or "").lower())


class FirmwareCoordinator(DataUpdateCoordinator[FirmwareStatus]):
    """Refresh installed firmware and check for stable releases periodically."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Set up the shared updater."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=NAME,
            update_interval=timedelta(seconds=30),
            always_update=False,
        )
        self._catalog_interval = 3600 * entry.options.get(
            CONF_CHECK_INTERVAL_HOURS, DEFAULT_CHECK_INTERVAL_HOURS
        )
        self._latest: str | None = None
        self._next_catalog_check = 0.0

    async def async_request_catalog_refresh(self) -> None:
        """Recheck the catalog when Home Assistant requests an update check."""
        self._next_catalog_check = 0.0
        await self.async_request_refresh()

    async def _async_update_data(self) -> FirmwareStatus:
        """Read firmware from ZHA and fetch the catalog when due."""
        radio = _read_radio(self.hass)
        if not radio.is_lmg21:
            return radio

        if monotonic() >= self._next_catalog_check:
            try:
                async with async_get_clientsession(self.hass).get(
                    CATALOG_URL, timeout=10
                ) as response:
                    response.raise_for_status()
                    catalog = await response.json(content_type=None)
                self._latest = latest_lmg21_version(catalog)
                if self._latest is None:
                    _LOGGER.debug("SONOFF catalog contains no stable LMG21 firmware")
            except (ClientError, TimeoutError, ValueError) as err:
                self._latest = None
                _LOGGER.debug("Unable to check SONOFF firmware catalog: %s", err)
            interval = self._catalog_interval if self._latest else _RETRY_INTERVAL
            self._next_catalog_check = monotonic() + interval

        return FirmwareStatus(radio.installed, self._latest, is_lmg21=True)


type FirmwareConfigEntry = ConfigEntry[FirmwareCoordinator]
