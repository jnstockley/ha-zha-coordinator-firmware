"""Validate installable HACS metadata, release tags, and brand images."""

import argparse
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components/zha_coordinator_firmware"
VERSION = re.compile(r"\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?")


def validate(tag: str | None = None) -> str:
    """Check the files that HACS and Home Assistant use to install a release."""
    manifest = json.loads((INTEGRATION / "manifest.json").read_text(encoding="utf-8"))
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not VERSION.fullmatch(version):
        raise ValueError(f"Invalid integration version: {version}")
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Tag {tag} does not match manifest version v{version}")
    if manifest["domain"] != INTEGRATION.name:
        raise ValueError("Manifest domain does not match the integration directory")
    if hacs["name"] != manifest["name"] or not hacs.get("homeassistant"):
        raise ValueError(
            "HACS needs a matching name and minimum Home Assistant version"
        )
    if not all(
        manifest.get(key) for key in ("documentation", "issue_tracker", "codeowners")
    ):
        raise ValueError(
            "The manifest needs documentation, an issue tracker, and an owner"
        )

    for path in (
        ROOT / "README.md",
        ROOT / "LICENSE",
        INTEGRATION / "__init__.py",
        INTEGRATION / "config_flow.py",
    ):
        if not path.is_file():
            raise ValueError(f"Missing release file: {path.relative_to(ROOT)}")

    strings = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
    translations = json.loads(
        (INTEGRATION / "translations/en.json").read_text(encoding="utf-8")
    )
    if strings != translations:
        raise ValueError("English translations must match strings.json")

    for filename, size in (("icon.png", 256), ("icon@2x.png", 512)):
        with (INTEGRATION / "brand" / filename).open("rb") as image:
            header = image.read(33)
        if (
            len(header) != 33
            or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
            or struct.unpack(">II", header[16:24]) != (size, size)
        ):
            raise ValueError(f"Brand {filename} must be a {size}x{size} PNG")
    return version


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    args = parser.parse_args()
    try:
        print(f"Validated ZHA Coordinator Firmware release {validate(args.tag)}")
    except (KeyError, OSError, ValueError) as err:
        parser.exit(1, f"Release validation failed: {err}\n")
