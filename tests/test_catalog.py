"""Test SONOFF catalog selection independently of Home Assistant I/O."""

from custom_components.zha_coordinator_firmware.catalog import latest_lmg21_version


def test_only_stable_lmg21_zigbee_versions_are_considered():
    """Unrelated images and beta builds never raise an update."""
    stable = {
        "dongleType": "Dongle-LMG21",
        "firmwareType": "Zigbee",
        "firmwareDesc": "stable",
    }
    entries = [
        stable | {"version": "10.0.0"},
        stable | {"version": "9.9.0"},
        stable | {"version": "bad"},
        stable | {"version": "99.0.0", "dongleType": "ZBDongle-E"},
        stable | {"version": "99.0.0", "firmwareType": "Zigbee Router"},
        stable | {"version": "99.0.0", "firmwareType": "OpenThread"},
        stable | {"version": "99.0.0", "firmwareType": "MultiPAN"},
        stable | {"version": "99.0.0", "firmwareDesc": "beta"},
        None,
    ]
    assert latest_lmg21_version({"firmwareList": entries}) == "10.0.0"


def test_invalid_or_empty_catalog_returns_no_version():
    """A bad response does not look like a firmware update."""
    for catalog in (None, [], {}, {"firmwareList": {}}, {"firmwareList": []}):
        assert latest_lmg21_version(catalog) is None
