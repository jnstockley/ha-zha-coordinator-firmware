"""Test firmware refresh and integration setup offline."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, Mock

import pytest
from aiohttp import ClientConnectionError
from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from custom_components.zha_coordinator_firmware import async_setup_entry, coordinator
from custom_components.zha_coordinator_firmware.coordinator import (
    FirmwareCoordinator,
    FirmwareStatus,
)

_CATALOG = {
    "firmwareList": [
        {
            "dongleType": "Dongle-LMG21",
            "firmwareType": "Zigbee",
            "firmwareDesc": "stable",
            "version": "8.0.2",
        }
    ]
}


@pytest.fixture
async def updater(monkeypatch, tmp_path, request):
    """Set up the real update coordinator with an offline catalog and fake ZHA."""
    hass = HomeAssistant(str(tmp_path))
    entry = SimpleNamespace(
        options=getattr(request, "param", {}), async_on_unload=Mock()
    )
    updater = FirmwareCoordinator(hass, entry)
    now = Mock(return_value=100.0)
    radio = Mock(return_value=FirmwareStatus("7.4.5", is_lmg21=True))
    response = MagicMock()
    response.json = AsyncMock(return_value=_CATALOG)
    session = MagicMock()
    session.get.return_value.__aenter__.return_value = response
    monkeypatch.setattr(coordinator, "monotonic", now)
    monkeypatch.setattr(coordinator, "_read_radio", radio)
    monkeypatch.setattr(
        coordinator, "async_get_clientsession", Mock(return_value=session)
    )
    yield updater, now, radio, session
    await updater.async_shutdown()


@pytest.mark.parametrize(
    ("updater", "interval_seconds"),
    [({}, 21600), ({"check_interval_hours": 2}, 7200)],
    indirect=["updater"],
)
async def test_caches_catalog_while_reading_current_firmware(updater, interval_seconds):
    """A 30-second radio refresh does not result in a second catalog request."""
    update, now, radio, session = updater
    assert await update._async_update_data() == FirmwareStatus("7.4.5", "8.0.2", True)
    now.return_value += 30
    radio.return_value = FirmwareStatus("7.5.0", is_lmg21=True)
    assert await update._async_update_data() == FirmwareStatus("7.5.0", "8.0.2", True)
    assert session.get.call_count == 1
    now.return_value = 100 + interval_seconds - 1
    await update._async_update_data()
    assert session.get.call_count == 1
    now.return_value += 1
    await update._async_update_data()
    assert session.get.call_count == 2


async def test_catalog_failure_keeps_diagnostics_and_retries(updater):
    """A catalog outage keeps the installed version available for diagnostics."""
    update, now, _, session = updater
    enter = session.get.return_value.__aenter__
    enter.side_effect = ClientConnectionError()
    assert await update._async_update_data() == FirmwareStatus("7.4.5", None, True)
    now.return_value += 30
    await update._async_update_data()
    assert session.get.call_count == 1
    now.return_value = 100 + 900
    enter.side_effect = None
    assert await update._async_update_data() == FirmwareStatus("7.4.5", "8.0.2", True)
    assert session.get.call_count == 2


async def test_no_catalog_request_for_other_radios(updater):
    """Other coordinators keep their diagnostic sensor without an update check."""
    update, _, radio, session = updater
    radio.return_value = FirmwareStatus("7.4.5")
    assert await update._async_update_data() == FirmwareStatus("7.4.5")
    session.get.assert_not_called()


async def test_a_requested_refresh_can_bypass_the_catalog_cache(updater):
    """Home Assistant's check for updates can refresh before the next scheduled check."""
    update, now, _, session = updater
    await update._async_update_data()
    now.return_value += 30
    await update.async_request_catalog_refresh()
    assert session.get.call_count == 2


async def test_setup_with_legacy_notification_option_forwards_update_platform(updater):
    """A saved notification preference still loads the native update platform only."""
    update, _, _, _ = updater
    hass = update.hass
    forward = AsyncMock()
    hass.config_entries = SimpleNamespace(async_forward_entry_setups=forward)
    notification_changed = Mock()
    unsubscribe = persistent_notification.async_register_callback(
        hass, notification_changed
    )
    entry = SimpleNamespace(
        options={"notify": True},
        state=ConfigEntryState.SETUP_IN_PROGRESS,
        pref_disable_polling=True,
        async_on_unload=Mock(),
        runtime_data=None,
    )

    try:
        assert await async_setup_entry(hass, entry)
        await hass.async_block_till_done()

        forward.assert_awaited_once_with(entry, [Platform.SENSOR, Platform.UPDATE])
        assert entry.runtime_data.data == FirmwareStatus("7.4.5", "8.0.2", True)
        notification_changed.assert_not_called()
    finally:
        unsubscribe()
        if entry.runtime_data is not None:
            await entry.runtime_data.async_shutdown()
