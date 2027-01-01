from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import pytest

from addon import updates


def metadata(tag: str, digest: str = "0" * 64) -> bytes:
    return json.dumps(
        {
            "tag_name": tag,
            "draft": False,
            "prerelease": False,
            "assets": [{"name": updates.ASSET, "digest": f"sha256:{digest}"}],
        }
    ).encode()


def archive(name: str, version: str) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as package:
        package.writestr(
            "manifest.json",
            json.dumps(
                {
                    "package": name,
                    "human_version": version,
                }
            ),
        )
        package.writestr("__init__.py", "")
    return output.getvalue()


def test_installed_version_matches_release_workflow() -> None:
    assert f'version = "{updates.VERSION}"' in Path("pyproject.toml").read_text()


def test_numeric_versions_and_fixed_download_origin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    package = archive(updates.PACKAGE, "2.10.0")
    digest = hashlib.sha256(package).hexdigest()
    urls = []

    def fetch(url: str, limit: int) -> bytes:
        urls.append(url)
        return metadata("v2.10.0", digest) if len(urls) == 1 else package

    monkeypatch.setattr(updates, "VERSION", "2.9.9")
    monkeypatch.setattr(updates, "_read", fetch)
    release = updates.check_release()
    assert release and updates.download_update(release) == package
    assert urls == [
        updates.LATEST_API,
        f"{updates.RELEASES}/download/v2.10.0/lofi-town.ankiaddon",
    ]


@pytest.mark.parametrize("tag", ["v1.3.1", "v2.0.0"])
def test_current_and_older_versions_are_ignored(
    monkeypatch: pytest.MonkeyPatch, tag: str
) -> None:
    monkeypatch.setattr(updates, "VERSION", "2.0.0")
    monkeypatch.setattr(updates, "_read", lambda *_: metadata(tag))
    assert updates.check_release() is None


@pytest.mark.parametrize(
    "data",
    [
        metadata("v2.0.0-rc1"),
        metadata("v2.0.0", "bad"),
        metadata("v2.0.0").replace(b"false", b"true"),
        metadata("v2.0.0").replace(b"lofi-town", b"other"),
    ],
)
def test_skip_unverified_or_unstable_releases(
    monkeypatch: pytest.MonkeyPatch, data: bytes
) -> None:
    monkeypatch.setattr(updates, "_read", lambda *_: data)
    with pytest.raises(ValueError):
        updates.check_release()


@pytest.mark.parametrize(
    "name,version",
    [
        ("other_addon", "2.0.0"),
        (updates.PACKAGE, "1.3.1"),
        (updates.PACKAGE, "2.0.0"),
    ],
)
def test_reject_wrong_addon_version_or_checksum(
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    version: str,
) -> None:
    package = archive(name, version)
    digest = hashlib.sha256(package).hexdigest()
    if name == updates.PACKAGE and version == "2.0.0":
        package += b"changed"
    monkeypatch.setattr(updates, "_read", lambda *_: package)
    with pytest.raises(ValueError):
        updates.download_update(updates.Release("2.0.0", digest))
