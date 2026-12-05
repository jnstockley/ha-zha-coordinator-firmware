"""Select stable coordinator firmware from the SONOFF catalog."""

import re

_VERSION = re.compile(
    r"v?([0-9]+\.[0-9]+\.[0-9]+)(?:\.([0-9]+))?(?:\s+build\s+[0-9]+|\s+\[GA\])?",
    re.IGNORECASE,
)


def normalize_version(raw: object) -> str | None:
    """Match Ember firmware strings to the SONOFF version format."""
    match = _VERSION.fullmatch(raw.strip()) if isinstance(raw, str) else None
    if match is None:
        return None
    version, revision = match.groups()
    if revision is not None and int(revision):
        return f"{version}.{revision}"
    return version


def version_key(version: str) -> tuple[int, ...]:
    """Compare dotted versions numerically."""
    return tuple(int(part) for part in version.split("."))


def latest_lmg21_version(catalog: object) -> str | None:
    """Return the newest stable Zigbee coordinator version for the LMG21."""
    entries = catalog.get("firmwareList") if isinstance(catalog, dict) else None
    if not isinstance(entries, list):
        return None

    versions = (
        normalize_version(entry.get("version"))
        for entry in entries
        if isinstance(entry, dict)
        and entry.get("dongleType") == "Dongle-LMG21"
        and entry.get("firmwareType") == "Zigbee"
        and entry.get("firmwareDesc") == "stable"
    )
    return max(
        (version for version in versions if version is not None),
        key=version_key,
        default=None,
    )
