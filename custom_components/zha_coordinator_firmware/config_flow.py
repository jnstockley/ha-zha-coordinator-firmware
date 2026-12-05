"""Set up ZHA Coordinator Firmware from the Home Assistant interface."""

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import UnitOfTime
from homeassistant.core import callback
from homeassistant.helpers.selector import NumberSelector, NumberSelectorConfig

from .const import CONF_CHECK_INTERVAL_HOURS, DEFAULT_CHECK_INTERVAL_HOURS, DOMAIN, NAME


class ZHACoordinatorFirmwareConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure one firmware sensor for the active ZHA coordinator."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowWithReload:
        """Return the firmware check settings flow."""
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


class FirmwareOptionsFlow(OptionsFlowWithReload):
    """Configure how often to check for new firmware."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show or save the check interval."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        interval = self.config_entry.options.get(
            CONF_CHECK_INTERVAL_HOURS, DEFAULT_CHECK_INTERVAL_HOURS
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_CHECK_INTERVAL_HOURS, default=interval
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=1, unit_of_measurement=UnitOfTime.HOURS
                        )
                    )
                }
            ),
        )
