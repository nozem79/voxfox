"""Automatic language choice between the two slots (voxfox_core.langpick)."""

import pytest

from voxfox_core import langpick

pytestmark = pytest.mark.skipif(not langpick.auto_language_available(),
                                reason="python3-langdetect is not installed")

NL = "Dit is een Nederlandse tekst over het weer van vandaag en morgen in Haarlem."
EN = "This is an English text about the weather today and tomorrow in London."
DE = "Das ist ein deutscher Text über das Wetter von heute und morgen in Berlin."


def _state(on=True, a="English", b="Dutch"):
    return {"auto_language": on, "slot1": {"lang": a}, "slot2": {"lang": b}}


def test_text_goes_to_the_slot_of_its_language():
    st = _state()
    assert langpick.pick_slot(NL, st, "slot1") == "slot2"
    assert langpick.pick_slot(EN, st, "slot2") == "slot1"


def test_works_whichever_slot_holds_which_language():
    st = _state(a="Dutch", b="English")
    assert langpick.pick_slot(NL, st, "slot2") == "slot1"
    assert langpick.pick_slot(EN, st, "slot1") == "slot2"


def test_off_keeps_the_active_slot():
    assert langpick.pick_slot(NL, _state(on=False), "slot1") == "slot1"


def test_third_language_keeps_the_active_slot():
    st = _state()
    assert langpick.pick_slot(DE, st, "slot1") == "slot1"
    assert langpick.pick_slot(DE, st, "slot2") == "slot2"


def test_short_text_keeps_the_active_slot():
    assert langpick.pick_slot("Hallo daar", _state(), "slot1") == "slot1"
    assert langpick.pick_slot("", _state(), "slot2") == "slot2"


def test_same_language_in_both_slots_keeps_the_active_slot():
    st = _state(a="Dutch", b="Dutch")
    assert langpick.pick_slot(NL, st, "slot1") == "slot1"


def test_unknown_language_name_keeps_the_active_slot():
    st = _state(a="Klingon")
    assert langpick.pick_slot(NL, st, "slot1") == "slot1"


def test_cfg_for_text_returns_the_slot_settings():
    st = _state()
    st["slot2"]["voice"] = "nl_NL-alex-medium"
    assert langpick.cfg_for_text(NL, st, "slot1") is st["slot2"]


def test_same_text_always_gives_the_same_answer():
    st = _state()
    mixed = "Het weer is nice today maar morgen wordt het beter volgens de weerman."
    answers = {langpick.pick_slot(mixed, st, "slot1") for _ in range(20)}
    assert len(answers) == 1


def test_without_the_package_nothing_changes(monkeypatch):
    monkeypatch.setattr(langpick, "_HAVE_LANGDETECT", False)
    assert langpick.pick_slot(NL, _state(), "slot1") == "slot1"


def test_state_default_is_off_and_normalised(tmp_path, monkeypatch):
    from voxfox_core import state
    assert state.DEFAULT_STATE["auto_language"] is False


def test_reload_finds_the_package_again():
    assert langpick.reload_langdetect() is True
    assert langpick.auto_language_available() is True
    assert langpick.pick_slot(NL, _state(), "slot1") == "slot2"
