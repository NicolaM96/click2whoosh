"""Is there a newer release? Asks GitHub's public API. No windows here: the menu in app.py shows the result.

Only a generic User-Agent is sent, never anything about the user.
"""

import json
import ssl
import urllib.request
from typing import NamedTuple

import certifi

GITHUB_REPO = "NicolaM96/click2whoosh"
LATEST_RELEASE_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
LATEST_RELEASE_PAGE = f"https://github.com/{GITHUB_REPO}/releases/latest"


class Release(NamedTuple):
    version: str  # without a leading "v"
    page: str  # where to download it


def version_tuple(version: str) -> tuple[int, ...]:
    """"v1.2.0" / "1.2" -> (1, 2, 0...); non-numeric parts make it uncomparable (empty tuple)."""
    try:
        return tuple(int(part) for part in version.strip().lstrip("vV").split("."))
    except ValueError:
        return ()


def is_newer_version(latest: str, current: str) -> bool:
    """Whether the latest release is newer than the installed one (shorter versions zero-padded)."""
    a, b = version_tuple(latest), version_tuple(current)
    if not a or not b:
        return False
    length = max(len(a), len(b))
    return a + (0,) * (length - len(a)) > b + (0,) * (length - len(b))


def latest_release() -> Release:
    """GitHub's latest release. Raises OSError (no network, rate limit...) or ValueError (unexpected answer)."""
    request = urllib.request.Request(LATEST_RELEASE_API, headers={
        "User-Agent": "Click2Whoosh", "Accept": "application/vnd.github+json"})
    # Python from python.org has no root certificates of its own: certifi brings them (PyInstaller bundles them).
    context = ssl.create_default_context(cafile=certifi.where())
    with urllib.request.urlopen(request, timeout=10, context=context) as response:
        data = json.load(response)
    return Release(str(data.get("tag_name", "")).lstrip("vV"), str(data.get("html_url") or LATEST_RELEASE_PAGE))
