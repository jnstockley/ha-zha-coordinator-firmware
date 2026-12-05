"""Test refresh, retry, and in-app notification behavior offline."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, Mock

import pytest
from aiohttp import ClientConnectionError
from homeassistant.core import HomeAssistant

from custom_components.zha_coordinator_firmware import coordinator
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
async def updater(monkeypatch, tmp_path):
    """Set up the real update coordinator with an offline catalog and fake ZHA."""
    hass = HomeAssistant(str(tmp_path))
    entry = SimpleNamespace(options={}, async_on_unload=Mock())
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


async def test_caches_catalog_while_reading_current_firmware(updater):
    """A 30-second radio refresh does not result in a second catalog request."""
    update, now, radio, session = updater
    assert await update._async_update_data() == FirmwareStatus("7.4.5", "8.0.2", True)
    now.return_value += 30
    radio.return_value = FirmwareStatus("7.5.0", is_lmg21=True)
    assert await update._async_update_data() == FirmwareStatus("7.5.0", "8.0.2", True)
    assert session.get.call_count == 1
    now.return_value = 100 + 86400
    await update._async_update_data()
    assert session.get.call_count == 2


async def test_catalog_failure_keeps_diagnostics_and_retries(updater):
    """A catalog outage disables the alert without hiding the installed version."""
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
    """Home Assistant's check for updates can refresh before the daily interval."""
    update, now, _, session = updater
    await update._async_update_data()
    now.return_value += 30
    await update.async_request_catalog_refresh()
    assert session.get.call_count == 2


async def test_alert_is_deduplicated_and_dismissed_after_upgrade(updater, monkeypatch):
    """A notification updates per version pair and clears at the current version."""
    update, _, _, _ = updater
    create, dismiss = Mock(), Mock()
    monkeypatch.setattr(coordinator.persistent_notification, "async_create", create)
    monkeypatch.setattr(coordinator.persistent_notification, "async_dismiss", dismiss)
    update.data = FirmwareStatus("7.4.5", "8.0.2", True)
    update.async_update_notification()
    update.async_update_notification()
    assert create.call_count == 1
    update.data = FirmwareStatus("7.5.0", "8.0.2", True)
    update.async_update_notification()
    assert create.call_count == 2
    assert "7.5.0" in create.call_args.args[1]
    update.data = FirmwareStatus("8.0.2", "8.0.2", True)
    update.async_update_notification()
    dismiss.assert_called_once_with(update.hass, "sonoff_lmg21_firmware")


async def test_notification_can_be_disabled(updater, monkeypatch):
    """The options toggle suppresses notices and clears a previous alert."""
    update, _, _, _ = updater
    create, dismiss = Mock(), Mock()
    monkeypatch.setattr(coordinator.persistent_notification, "async_create", create)
    monkeypatch.setattr(coordinator.persistent_notification, "async_dismiss", dismiss)
    entry = SimpleNamespace(options={"notify": False}, async_on_unload=Mock())
    disabled = FirmwareCoordinator(update.hass, entry)
    disabled.data = FirmwareStatus("7.4.5", "8.0.2", True)
    disabled.async_update_notification()
    create.assert_not_called()
    dismiss.assert_called_once_with(update.hass, "sonoff_lmg21_firmware")
    await disabled.async_shutdown()


async def test_notification_clears_when_the_version_is_unknown(updater, monkeypatch):
    """Loss of the old gateway or catalog clears an unverifiable notice."""
    update, _, _, _ = updater
    create, dismiss = Mock(), Mock()
    monkeypatch.setattr(coordinator.persistent_notification, "async_create", create)
    monkeypatch.setattr(coordinator.persistent_notification, "async_dismiss", dismiss)
    update.data = FirmwareStatus("7.4.5", "8.0.2", True)
    update.async_update_notification()
    update.data = FirmwareStatus()
    update.async_update_notification()
    dismiss.assert_called_once_with(update.hass, "sonoff_lmg21_firmware")
    update.data = FirmwareStatus("7.4.5", "8.0.2", True)
    update.async_update_notification()
    assert create.call_count == 2
