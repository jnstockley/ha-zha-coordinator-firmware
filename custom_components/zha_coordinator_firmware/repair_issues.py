"""Show available SONOFF LMG21 firmware in Home Assistant Repairs."""

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .catalog import version_key
from .const import DOMAIN, FLASHER_URL
from .coordinator import FirmwareStatus

_ISSUE_KEY = "firmware_update_available"
_ISSUE_PREFIX = f"{_ISSUE_KEY}_"


@callback
def async_clear_firmware_repairs(
    hass: HomeAssistant, *, keep_issue_id: str | None = None
) -> None:
    """Remove firmware repairs, optionally keeping the current release's issue."""
    registry = ir.async_get(hass)
    for domain, issue_id in tuple(registry.issues):
        if (
            domain == DOMAIN
            and issue_id.startswith(_ISSUE_PREFIX)
            and issue_id != keep_issue_id
        ):
            registry.async_delete(domain, issue_id)


@callback
def async_update_firmware_repair(hass: HomeAssistant, status: FirmwareStatus) -> None:
    """Show the current release in Repairs and preserve its ignored status."""
    installed, latest = status.installed, status.latest
    if installed is None:
        return
    if not status.is_lmg21:
        async_clear_firmware_repairs(hass)
        return
    if latest is None:
        return
    if version_key(latest) <= version_key(installed):
        async_clear_firmware_repairs(hass)
        return

    issue_id = f"{_ISSUE_PREFIX}{latest}"
    async_clear_firmware_repairs(hass, keep_issue_id=issue_id)
    ir.async_create_issue(
        hass,
        DOMAIN,
        issue_id,
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key=_ISSUE_KEY,
        translation_placeholders={
            "installed_version": installed,
            "latest_version": latest,
        },
        learn_more_url=FLASHER_URL,
    )
