"""Voice files with phonemes of more than one character (newer Piper)."""

import json

from voxfox_core.piper import make_voice_config_compatible


def _write(tmp_path, cfg):
    p = tmp_path / "v.onnx.json"
    p.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    return p


def test_multi_character_phonemes_are_dropped(tmp_path):
    p = _write(tmp_path, {
        "phoneme_id_map": {"_": [0], "a": [14], "ɑː": [161]},
        "phoneme_map": {"x": ["k"], "ab": ["c"], "y": ["iː"]},
        "phoneme_silence": {".": 0.2, "..": 0.4},
        "audio": {"sample_rate": 22050},
    })
    assert make_voice_config_compatible(str(p)) is True
    cfg = json.loads(p.read_text(encoding="utf-8"))
    assert cfg["phoneme_id_map"] == {"_": [0], "a": [14]}
    assert cfg["phoneme_map"] == {"x": ["k"]}
    assert cfg["phoneme_silence"] == {".": 0.2}
    assert cfg["audio"] == {"sample_rate": 22050}


def test_a_compatible_file_is_left_alone(tmp_path):
    p = _write(tmp_path, {"phoneme_id_map": {"_": [0], "ɑ": [51]}})
    before = p.read_bytes()
    assert make_voice_config_compatible(str(p)) is False
    assert p.read_bytes() == before


def test_missing_or_broken_file_is_no_error(tmp_path):
    assert make_voice_config_compatible(str(tmp_path / "nope.json")) is False
    bad = tmp_path / "bad.onnx.json"
    bad.write_text("{not json", encoding="utf-8")
    assert make_voice_config_compatible(str(bad)) is False
