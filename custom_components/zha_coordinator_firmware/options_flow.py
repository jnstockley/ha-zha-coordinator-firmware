"""Configure Home Assistant firmware notifications."""

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlowResult, OptionsFlowWithReload

from .const import CONF_NOTIFY


class FirmwareOptionsFlow(OptionsFlowWithReload):
    """Manage the notification preference."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show or save the in-app notification option."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_NOTIFY,
                        default=self.config_entry.options.get(CONF_NOTIFY, True),
                    ): bool
                }
            ),
        )
