from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from urllib.request import Request, urlopen

PACKAGE = "lofi_town_anki"
VERSION: str = json.loads(
    Path(__file__).with_name("manifest.json").read_text(encoding="utf-8")
)["human_version"]
RELEASES = "https://github.com/lofi-town/lofi-town-anki/releases"
LATEST_API = "https://api.github.com/repos/lofi-town/lofi-town-anki/releases/latest"
ASSET = "lofi-town.ankiaddon"
MAX_SIZE = 8 * 1024 * 1024


@dataclass(frozen=True)
class Release:
    version: str
    digest: str


def _read(url: str, limit: int) -> bytes:
    request = Request(url, headers={"User-Agent": "Lofi-Town-Anki"})
    with urlopen(request, timeout=15) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("Expected an HTTPS response")
        data: bytes = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Unexpected release size")
    return data


def _version(value: str) -> tuple[int, ...]:
    if not re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}", value):
        raise ValueError("Invalid release version")
    return tuple(map(int, value.split(".")))


def check_release() -> Release | None:
    metadata = json.loads(_read(LATEST_API, 512 * 1024))
    tag = metadata["tag_name"]
    if metadata["draft"] or metadata["prerelease"] or not tag.startswith("v"):
        raise ValueError("Expected a published stable release")
    version = tag[1:]
    if _version(version) <= _version(VERSION):
        return None
    for asset in metadata["assets"]:
        if asset["name"] == ASSET:
            digest = asset.get("digest") or ""
            if re.fullmatch("sha256:[a-f0-9]{64}", digest):
                return Release(version, digest[7:])
    raise ValueError("No verified package available")


def download_update(release: Release) -> bytes:
    if _version(release.version) <= _version(VERSION):
        raise ValueError("Expected a newer version")
    data = _read(f"{RELEASES}/download/v{release.version}/{ASSET}", MAX_SIZE)
    if hashlib.sha256(data).hexdigest() != release.digest:
        raise ValueError("The package checksum did not match")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > 4 * MAX_SIZE:
            raise ValueError("Unexpected archive size")
        manifest = json.loads(archive.read("manifest.json"))
        if (
            manifest.get("package") != PACKAGE
            or manifest.get("human_version") != release.version
            or "__init__.py" not in archive.namelist()
            or archive.testzip() is not None
        ):
            raise ValueError("The package does not match this release")
    return data
