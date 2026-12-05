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
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
)

from .const import (
    CONF_CHECK_INTERVAL_HOURS,
    CONF_SHOW_REPAIRS,
    DEFAULT_CHECK_INTERVAL_HOURS,
    DEFAULT_SHOW_REPAIRS,
    DOMAIN,
    NAME,
)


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
    """Configure firmware checks and their Repairs entry."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show or save the firmware update settings."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        options = self.config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_CHECK_INTERVAL_HOURS,
                        default=options.get(
                            CONF_CHECK_INTERVAL_HOURS, DEFAULT_CHECK_INTERVAL_HOURS
                        ),
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=1, unit_of_measurement=UnitOfTime.HOURS
                        )
                    ),
                    vol.Required(
                        CONF_SHOW_REPAIRS,
                        default=options.get(CONF_SHOW_REPAIRS, DEFAULT_SHOW_REPAIRS),
                    ): BooleanSelector(),
                }
            ),
        )
