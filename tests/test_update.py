"""Test Home Assistant Update behavior and coordinator model discovery."""

from types import SimpleNamespace
from unittest.mock import Mock

from custom_components.zha_coordinator_firmware.coordinator import FirmwareStatus
from custom_components.zha_coordinator_firmware.update import (
    SonoffLMG21FirmwareUpdate,
    async_setup_entry,
)


def test_update_is_read_only_and_compares_versions():
    """A stable release marks the entity on without exposing install support."""
    data = SimpleNamespace(
        data=FirmwareStatus("7.4.5", "8.0.2", True), last_update_success=True
    )
    update = SonoffLMG21FirmwareUpdate(data)
    assert update.available
    assert update.state == "on"
    assert not update.supported_features
    assert update.release_url
    assert f"[SONOFF Dongle Flasher]({update.release_url})" in update.release_summary
    data.data = FirmwareStatus("8.0.2", "8.0.2", True)
    assert update.state == "off"
    data.data = FirmwareStatus("8.0.2", None, True)
    assert not update.available


async def test_update_entity_is_added_once_after_zha_appears():
    """A slow ZHA startup can discover the LMG21 after platform setup."""
    data = SimpleNamespace(data=FirmwareStatus(), async_add_listener=Mock())
    add = Mock()
    entry = SimpleNamespace(runtime_data=data, async_on_unload=Mock())
    await async_setup_entry(None, entry, add)
    add.assert_not_called()
    (listener,) = data.async_add_listener.call_args.args

    data.data = FirmwareStatus("7.4.5")
    listener()
    add.assert_not_called()
    data.data = FirmwareStatus("7.4.5", "8.0.2", True)
    listener()
    listener()
    add.assert_called_once()
