"""Offline tests for the sensor and ZHA state extraction."""

import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest
from homeassistant.const import EntityCategory

from custom_components.zha_coordinator_firmware import coordinator
from custom_components.zha_coordinator_firmware.coordinator import FirmwareStatus
from custom_components.zha_coordinator_firmware.sensor import (
    ZHACoordinatorFirmwareSensor,
    async_setup_entry,
)


@pytest.fixture
def gateway(monkeypatch):
    """Simulate the ZHA gateway without opening a serial port."""
    node = SimpleNamespace(version=None, ieee="test-ieee", model="Dongle-LMG21")
    gateway = SimpleNamespace(state=SimpleNamespace(node_info=node))
    helpers = ModuleType("homeassistant.components.zha.helpers")

    def get_zha_gateway(hass):
        if gateway.state is None:
            raise ValueError("No gateway object exists")
        return gateway

    helpers.get_zha_gateway = get_zha_gateway
    monkeypatch.setitem(sys.modules, helpers.__name__, helpers)
    monkeypatch.setattr(coordinator.dr, "async_get", Mock())
    coordinator.dr.async_get.return_value.async_get_device.return_value = None
    return gateway


@pytest.mark.parametrize(
    ("reported", "expected"),
    [
        ("7.4.5 [GA]", "7.4.5"),
        ("8.0.2.0 build 397", "8.0.2"),
        ("8.0.2.3 build 397", "8.0.2.3"),
        ("unknown", None),
        (None, None),
    ],
)
def test_reads_and_normalizes_active_firmware(gateway, reported, expected):
    """The sensor exposes a version the SONOFF catalog can compare."""
    gateway.state.node_info.version = reported
    data = coordinator._read_radio(None)
    assert data.is_lmg21
    sensor = ZHACoordinatorFirmwareSensor(
        SimpleNamespace(data=data, last_update_success=True)
    )
    assert sensor.native_value == expected
    assert sensor.available is (expected is not None)
    assert sensor.entity_category is EntityCategory.DIAGNOSTIC


def test_missing_gateway_returns_unavailable(gateway):
    """A stopped or reloading ZHA gateway does not expose a stale version."""
    gateway.state = None
    assert coordinator._read_radio(None) == FirmwareStatus()


def test_registry_can_identify_lmg21(gateway):
    """The active device's registry row can supply a missing model."""
    gateway.state.node_info.model = None
    registry = coordinator.dr.async_get.return_value
    registry.async_get_device.return_value = SimpleNamespace(
        model="SONOFF Dongle-LMG21"
    )
    assert coordinator._read_radio(None).is_lmg21
    registry.async_get_device.assert_called_once_with(
        identifiers={("zha", "test-ieee")}
    )


def test_live_model_overrules_stale_registry(gateway):
    """A reused coordinator address does not apply the old model's catalog."""
    gateway.state.node_info.model = "ZBDongle-E"
    registry = coordinator.dr.async_get.return_value
    registry.async_get_device.return_value = SimpleNamespace(
        model="SONOFF Dongle-LMG21"
    )
    assert not coordinator._read_radio(None).is_lmg21
    registry.async_get_device.assert_not_called()


async def test_preserves_the_original_sensor_identity():
    """Existing installations retain the installed-version sensor entity."""
    data = SimpleNamespace(data=FirmwareStatus(), last_update_success=True)
    add_entities = Mock()
    await async_setup_entry(None, SimpleNamespace(runtime_data=data), add_entities)

    (sensor,) = add_entities.call_args.args[0]
    assert sensor.entity_id == "sensor.zha_coordinator_firmware"
    assert sensor.unique_id == "zha_coordinator_firmware"
