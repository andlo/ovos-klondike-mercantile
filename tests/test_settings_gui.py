"""Settings and GUI detection in the crawler (detect_settings_and_gui, #77).
Run: python3 tests/test_settings_gui.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_klondike_data as g  # noqa: E402


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        raise SystemExit(1)


def detect(paths, code="", component_type="Skill", fields=()):
    g.repo_tree.cache_clear()
    g.gh_ok = lambda *a, **k: {"tree": [{"type": "blob", "path": p} for p in paths]}
    g.fetch_file_with_package_fallback = lambda *a, **k: code
    return g.detect_settings_and_gui("o/r", "main", "ovos-skill-x", component_type, list(fields))


check("controlpanel.json is its own page",
      detect(["ovos_skill_x/controlpanel.json", "ovos_skill_x/settingsmeta.json"])[0] == "page")
check("settingsmeta.json alone is fields", detect(["settingsmeta.json"])[0] == "fields")
check("fields read from settingsmeta count even if the tree failed",
      detect([], fields=[{"name": "a"}])[0] == "fields")
check("no settings", detect(["README.md"])[0] is None)
check("one in tests/ does not count", detect(["tests/controlpanel.json"])[0] is None)
check(".qml pages are its own GUI", detect(["ovos_skill_x/gui/qt5/main.qml"])[1] == "own")
check("show_text is the shared GUI", detect([], code="self.gui.show_text(ip)")[1] == "basic")
check("GUI values are the shared GUI", detect([], code="self.gui['title'] = x")[1] == "basic")
check("no GUI", detect([], code="self.speak_dialog('x')")[1] is None)
check("a plugin's code is not read for GUI", detect([], code="self.gui.show_text(x)", component_type="TTS Plugin")[1] is None)
