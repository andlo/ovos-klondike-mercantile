"""An adventure for ovos-skill-adventure is an Adventure Plugin, not a Skill -
even with a skill.json per language (for the stores' texts)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import generate_klondike_data as g  # noqa: E402

PYPROJECT = '''
[project]
name = "ovos-adventure-plugin-night-watch"

[project.entry-points."ovos.adventure"]
night-watch = "ovos_adventure_plugin_night_watch:folder"
'''


def test_the_group_is_found():
    assert "ovos.adventure" in g.derive_entry_point_groups("", PYPROJECT)


def test_it_is_an_adventure_plugin():
    assert g.derive_component_type(g.derive_entry_point_groups("", PYPROJECT)) == "Adventure Plugin"


def test_a_skill_is_still_a_skill():
    skill = '[project.entry-points."opm.skill"]\n"x.y" = "x:Skill"\n'
    assert g.derive_component_type(g.derive_entry_point_groups("", skill)) == "Skill"
