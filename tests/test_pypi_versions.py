"""PyPI versions are refreshed for every entry on every run, without the network:
PyPI's own version (the newest final release when there is one) and the newest
release, pre-releases included (pypi_latest)."""
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate_klondike_data as g  # noqa: E402

FILES = [{"filename": "x.whl", "yanked": False}]
PYPI = {
    "ovos-skill-band": {"info": {"version": "0.2.0"},
                        "releases": {"0.2.0": FILES, "0.3.0a10": FILES, "0.3.0a2": FILES,
                                     "0.4.0a1": [{"filename": "y.whl", "yanked": True}], "0.5.0": []}},
    "ovos-skill-coach": {"info": {"version": "0.1.0a17"},
                         "releases": {"0.1.0a4": FILES, "0.1.0a17": FILES}},
}


def fake_urlopen(req, timeout=None):
    name = req.full_url.split("/pypi/")[1].split("/")[0]
    if name not in PYPI:
        raise OSError("404")
    return io.BytesIO(json.dumps(PYPI[name]).encode())


def test_versions(monkeypatch):
    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    # alphas count, yanked and empty releases do not
    assert g.pypi_versions("ovos-skill-band") == ("0.2.0", "0.3.0a10")
    assert g.pypi_versions("ovos-skill-coach") == ("0.1.0a17", "0.1.0a17")
    assert g.pypi_versions("not-there") == (None, None)


def test_every_entry_is_refreshed(monkeypatch):
    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    entries = [{"package_name": "ovos-skill-coach", "on_pypi": True, "pypi_version": "0.1.0a4"},
               {"package_name": "ovos-skill-band", "on_pypi": True, "pypi_version": "0.2.0"},
               {"package_name": "not-there", "on_pypi": True, "pypi_version": "1.0"},
               {"package_name": None, "on_pypi": False}]
    assert g.refresh_pypi_versions(entries) == 1
    assert entries[0] == {"package_name": "ovos-skill-coach", "on_pypi": True,
                          "pypi_version": "0.1.0a17", "pypi_latest": "0.1.0a17"}
    assert entries[1]["pypi_latest"] == "0.3.0a10" and entries[1]["pypi_version"] == "0.2.0"
    assert entries[2] == {"package_name": "not-there", "on_pypi": True, "pypi_version": "1.0"}   # kept



def test_newly_published_is_found_the_same_night(monkeypatch):
    """An entry crawled before it was on PyPI is marked on PyPI as soon as it
    is, and leaves tier 2 when its GitHub release is there too."""
    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    asked = []

    def release_of(repo):
        asked.append(repo)
        return "v0.1.0a17" if repo == "emkay-voice/ovos-skill-coach" else None

    coach = {"package_name": "ovos-skill-coach", "on_pypi": False, "has_release": False, "tier": 2,
             "pypi_version": None, "source": "https://github.com/emkay-voice/ovos-skill-coach"}
    band = {"package_name": "ovos-skill-band", "on_pypi": False, "has_release": False, "tier": 2,
            "pypi_version": None, "source": "https://github.com/someone/ovos-skill-band"}
    gone = {"package_name": "not-there", "on_pypi": False, "has_release": False, "tier": 2,
            "source": "https://github.com/someone/not-there"}
    infra = {"package_name": "ovos-skill-coach", "on_pypi": False, "tier": None,
             "source": "https://github.com/someone/infra"}
    assert g.refresh_pypi_versions([coach, band, gone, infra], release_of=release_of) == 2
    assert coach["on_pypi"] and coach["has_release"] and coach["tier"] == 1
    assert coach["pypi_version"] == "0.1.0a17"
    assert band["on_pypi"] and not band["has_release"] and band["tier"] == 2   # no release yet
    assert not gone["on_pypi"] and gone["tier"] == 2
    assert not infra["on_pypi"] and infra["tier"] is None                      # never touched
    assert asked == ["emkay-voice/ovos-skill-coach", "someone/ovos-skill-band"]
