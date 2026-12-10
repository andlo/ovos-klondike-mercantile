#!/usr/bin/env python3
"""Known repos that changed since Klondike last read them are read again
first (pick_changed), without the network:

1. a repo pushed to after its entry was built is picked; one that wasn't, isn't
2. an entry from before pushed_at was kept is compared with its last_updated
3. most recently pushed first, at most the cap
4. a repo with no pushed_at (found only by code search) or no entry is left
   to the rotation
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from generate_klondike_data import pick_changed  # noqa: E402

fails = 0


def ok(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += not cond


PREVIOUS = {
    "emkay-voice-ovos-skill-religion-teacher": {"pushed_at": "2026-12-09T22:10:20Z"},
    "emkay-voice-ovos-skill-math-teacher": {"pushed_at": "2026-12-10T08:00:00Z"},
    # built before entries kept pushed_at: the PyPI release date
    "andlo-ovos-skill-old": {"last_updated": "2026-12-01T10:00:00.123456Z"},
    "andlo-ovos-skill-quiet": {"last_updated": "2026-12-05T10:00:00Z"},
}
KNOWN = ["emkay-voice/ovos-skill-religion-teacher", "emkay-voice/ovos-skill-math-teacher",
         "andlo/ovos-skill-old", "andlo/ovos-skill-quiet", "someone/no-pushed-at", "someone/no-entry"]
PUSHED = {
    "emkay-voice/ovos-skill-religion-teacher": "2026-12-10T09:14:46Z",  # twelve more languages
    "emkay-voice/ovos-skill-math-teacher": "2026-12-10T08:00:00Z",      # nothing since
    "andlo/ovos-skill-old": "2026-12-03T12:00:00Z",                     # after its release
    "andlo/ovos-skill-quiet": "2026-12-04T12:00:00Z",                   # before its release
    "someone/no-entry": "2026-12-10T12:00:00Z",
}


def test_changed():
    got = pick_changed(KNOWN, PUSHED, PREVIOUS, 60)
    ok("emkay-voice/ovos-skill-religion-teacher" in got, "a repo pushed to after its entry was built is read again")
    ok("emkay-voice/ovos-skill-math-teacher" not in got, "one that wasn't, isn't")
    ok("andlo/ovos-skill-old" in got and "andlo/ovos-skill-quiet" not in got,
       "an entry without pushed_at is compared with its last_updated")
    ok("someone/no-pushed-at" not in got and "someone/no-entry" not in got,
       "no pushed_at or no entry: left to the rotation")
    ok(got == ["emkay-voice/ovos-skill-religion-teacher", "andlo/ovos-skill-old"], f"most recently pushed first ({got})")
    ok(pick_changed(KNOWN, PUSHED, PREVIOUS, 1) == ["emkay-voice/ovos-skill-religion-teacher"], "at most the cap")


if __name__ == "__main__":
    test_changed()
    print("all ok" if not fails else f"{fails} failed")
    sys.exit(1 if fails else 0)
