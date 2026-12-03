#!/usr/bin/env python3
# Copyright (C) 2025 - Daniël Vos
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

"""voxfox_core.langpick — Automatic language choice between the two slots.

With "Detect language automatically" on, a text is read with the voice of
whichever slot (1 or 2) its language belongs to. Only those two languages
are candidates: a text in a third language, a text that is too short, or an
unclear result all keep the slot that was active. That is also what happens
without the optional python3-langdetect package.
"""

import threading

from .common import PIPER_LANG_TO_CODE, log

_HAVE_LANGDETECT = False
_detect_langs = None
# langdetect loads its language profiles on the first detection (about a
# fifth of a second) and that loading is not safe from two threads at once.
_lock = threading.Lock()
# The version VoxFox installs itself when the package is missing. Pinned:
# langdetect has not changed since 1.0.9 (2021), and a pinned version keeps
# a new, unknown release from being installed behind the user's back.
PIP_SPEC = "langdetect==1.0.9"


def reload_langdetect() -> bool:
    """(Re)try to import python3-langdetect, for after it was just installed.
    True when it is there."""
    global _HAVE_LANGDETECT, _detect_langs
    try:
        import importlib
        importlib.invalidate_caches()
        from langdetect import DetectorFactory, detect_langs
        DetectorFactory.seed = 0       # the same text always gives the same answer
        _detect_langs = detect_langs
        _HAVE_LANGDETECT = True
    except Exception:
        _HAVE_LANGDETECT = False
    return _HAVE_LANGDETECT


reload_langdetect()

# Shorter than this (letters only) is too little to tell languages apart.
MIN_LETTERS = 20
# Only the start of a long text is looked at: enough, and fast.
SAMPLE_CHARS = 2000
# Of the two candidates the winner needs this share of their combined
# probability; the two together need at least MIN_COVER of everything.
MIN_SHARE = 0.65
MIN_COVER = 0.30

# langdetect's own codes where they differ from the interface codes.
_LANGDETECT_CODE = {"zh": "zh-cn"}


def auto_language_available() -> bool:
    """True when python3-langdetect is installed."""
    return _HAVE_LANGDETECT


def _code_for(cfg):
    """The langdetect code for a slot's language, or None."""
    code = PIPER_LANG_TO_CODE.get((cfg or {}).get("lang", ""))
    return _LANGDETECT_CODE.get(code, code) if code else None


def choose_language(text, code_a, code_b):
    """0 if `text` is in language a, 1 if in b, None when unclear."""
    if not _HAVE_LANGDETECT or not code_a or not code_b or code_a == code_b:
        return None
    sample = (text or "")[:SAMPLE_CHARS]
    if sum(ch.isalpha() for ch in sample) < MIN_LETTERS:
        return None
    try:
        with _lock:
            found = _detect_langs(sample)
        probs = {l.lang: l.prob for l in found}
    except Exception as e:           # no features in the text, for instance
        log.debug(f"language detection failed: {e}")
        return None
    pa, pb = probs.get(code_a, 0.0), probs.get(code_b, 0.0)
    total = pa + pb
    if total < MIN_COVER:
        return None
    share = max(pa, pb) / total
    if share < MIN_SHARE:
        return None
    return 0 if pa >= pb else 1


def warm_up():
    """Load langdetect's language profiles in the background, so the first
    text read with detection on does not hold up the window."""
    if not _HAVE_LANGDETECT:
        return
    sample = "VoxFox reads this text aloud to warm up language detection."
    threading.Thread(target=lambda: choose_language(sample, "en", "nl"),
                     daemon=True, name="langdetect-warm-up").start()


def pick_slot(text, state, current="slot1"):
    """The slot ("slot1" or "slot2") to read `text` with.

    Returns `current` when the option is off, the package is missing, the
    slots share a language, or the language of the text is not clearly
    one of the two."""
    if not state.get("auto_language") or not _HAVE_LANGDETECT:
        return current
    a, b = _code_for(state.get("slot1")), _code_for(state.get("slot2"))
    which = choose_language(text, a, b)
    if which is None:
        return current
    return "slot1" if which == 0 else "slot2"


def cfg_for_text(text, state, current="slot1"):
    """The voice settings of the slot chosen by pick_slot()."""
    slot = pick_slot(text, state, current)
    if slot != current:
        log.debug(f"language detection: {current} -> {slot}")
    return state[slot]


__all__ = ["auto_language_available", "reload_langdetect", "choose_language",
           "warm_up", "pick_slot", "cfg_for_text"]
