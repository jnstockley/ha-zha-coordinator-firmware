"""Set up ZHA Coordinator Firmware from the Home Assistant interface."""

from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .const import DOMAIN, NAME
from .options_flow import FirmwareOptionsFlow


class ZHACoordinatorFirmwareConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure one firmware sensor for the active ZHA coordinator."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the notification settings flow."""
        return FirmwareOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add the sensor when a ZHA entry is configured."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if not self.hass.config_entries.async_entries(
            "zha", include_ignore=False, include_disabled=False
        ):
            return self.async_abort(reason="zha_not_configured")

        return self.async_create_entry(title=NAME, data={})
