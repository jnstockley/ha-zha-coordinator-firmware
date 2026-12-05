"""Offline tests for adding the firmware sensor through Home Assistant."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from homeassistant.data_entry_flow import FlowResultType

from custom_components.zha_coordinator_firmware.config_flow import (
    ZHACoordinatorFirmwareConfigFlow,
)
from custom_components.zha_coordinator_firmware.const import DOMAIN


async def test_without_zha_aborts(monkeypatch):
    """Don't add the integration when ZHA has no enabled configuration."""
    flow = ZHACoordinatorFirmwareConfigFlow()
    entries = Mock(return_value=[])
    flow.hass = SimpleNamespace(config_entries=SimpleNamespace(async_entries=entries))
    monkeypatch.setattr(flow, "async_set_unique_id", AsyncMock())
    monkeypatch.setattr(flow, "_abort_if_unique_id_configured", Mock())

    result = await flow.async_step_user()

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "zha_not_configured"
    entries.assert_called_once_with("zha", include_ignore=False, include_disabled=False)


async def test_with_zha_creates_singleton_entry(monkeypatch):
    """Adding the sensor requires no device selection or credentials."""
    flow = ZHACoordinatorFirmwareConfigFlow()
    flow.hass = SimpleNamespace(
        config_entries=SimpleNamespace(async_entries=Mock(return_value=[object()]))
    )
    set_id = AsyncMock()
    guard = Mock()
    monkeypatch.setattr(flow, "async_set_unique_id", set_id)
    monkeypatch.setattr(flow, "_abort_if_unique_id_configured", guard)
    monkeypatch.setattr(flow, "async_create_entry", Mock(return_value={"data": {}}))

    result = await flow.async_step_user()

    set_id.assert_awaited_once_with(DOMAIN)
    guard.assert_called_once_with()
    flow.async_create_entry.assert_called_once_with(
        title="ZHA Coordinator Firmware", data={}
    )
    assert result["data"] == {}
