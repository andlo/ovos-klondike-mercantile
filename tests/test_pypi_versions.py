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

