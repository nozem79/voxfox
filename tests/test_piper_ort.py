"""Piper via onnxruntime, with the Piper engine as fallback."""

from voxfox_core import piper


def test_threads_default_and_override(monkeypatch):
    monkeypatch.delenv("VOXFOX_PIPER_THREADS", raising=False)
    monkeypatch.setattr(piper.os, "cpu_count", lambda: 14)
    assert piper.piper_threads() == 2
    monkeypatch.setattr(piper.os, "cpu_count", lambda: 2)
    assert piper.piper_threads() == 1
    monkeypatch.setenv("VOXFOX_PIPER_THREADS", "4")
    assert piper.piper_threads() == 4
    monkeypatch.setenv("VOXFOX_PIPER_THREADS", "veel")
    assert piper.piper_threads() == 1


class _Boom:
    ok = None

    def available(self):
        return True

    def synth(self, *a, **k):
        raise RuntimeError("kapot")


class _Engine:
    calls = 0

    def synth(self, *a, **k):
        self.calls += 1
        return "/tmp/x.wav"


def test_falls_back_to_the_engine_and_stops_trying(tmp_path, monkeypatch):
    c = piper._PiperChooser()
    c.ort, c.engine = _Boom(), _Engine()
    model = str(tmp_path / "v.onnx")
    assert c.synth("hallo", model, 1.0, 0.1) == "/tmp/x.wav"
    assert c.ort.ok is False
    assert c.engine.calls == 1


def test_no_onnxruntime_means_the_engine(monkeypatch):
    o = piper._OrtPiper()
    monkeypatch.setattr(piper.os.path, "isfile", lambda p: False)
    assert o.available() is False
