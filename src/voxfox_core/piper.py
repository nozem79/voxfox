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

"""voxfox_core.piper — The persistent Piper process that keeps a voice
model loaded between utterances.
"""

import json, os, subprocess, tempfile, threading
from .common import PIPER_BIN, PIPER_DIR, log, ram_tmpdir


# ── Persistent Piper server ────────────────────────────────────────────────────

def make_voice_config_compatible(path):
    """Make a voice's .onnx.json readable for the Piper engine VoxFox uses.

    Newer voice files on Hugging Face list phonemes of more than one
    character (for newer Piper versions). The Piper 1.2.0 engine refuses the
    whole voice when it sees one ("is not a single codepoint") and says
    nothing else, so there is no sound. Its own phonemizer only ever produces
    single characters, so those entries are never used by it: dropping them
    keeps the voice exactly as it sounded before. Returns True when the file
    was changed. Safe to call every time; a file that is fine is not written.
    """
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        return False
    changed = False
    for key in ("phoneme_id_map", "phoneme_silence"):
        table = cfg.get(key)
        if isinstance(table, dict):
            bad = [k for k in table if len(k) != 1]
            for k in bad:
                del table[k]
            changed = changed or bool(bad)
    pmap = cfg.get("phoneme_map")
    if isinstance(pmap, dict):
        for k in list(pmap):
            vals = pmap[k] if isinstance(pmap[k], list) else []
            keep = [v for v in vals if isinstance(v, str) and len(v) == 1]
            if len(k) != 1 or not keep:
                del pmap[k]
                changed = True
            elif keep != vals:
                pmap[k] = keep
                changed = True
    if not changed:
        return False
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        log.info(f"Voice file made compatible with Piper 1.2.0: {os.path.basename(path)}")
        return True
    except Exception as e:
        log.error(f"Could not adjust voice file {path}: {e}")
        try:
            os.unlink(tmp)
        except Exception:
            pass
        return False


class _PiperServer:
    """Keep a Piper process alive between synthesis calls so the ONNX model
    stays loaded in memory. Without this, every call to speak() pays a
    ~0.5–1 s model-load penalty — audible as the gap before the first word.

    Protocol:
    - Piper is started with --output_dir pointing at a private temp directory
      and --json-input so we can pass per-line parameters (length_scale,
      sentence_silence) alongside the text.
    - We write one JSON line per chunk to stdin; Piper writes one WAV to the
      output dir and prints its filename to stdout. We block on that stdout
      line to know when the WAV is ready.
    - If Piper dies (crash, model swap, parameter change) the server restarts
      automatically on the next synthesis request.

    One server instance is kept per (voice, length_scale, sentence_silence)
    combination. When the slot changes (different voice or speed/pitch) the
    old process is replaced.
    """

    def __init__(self):
        self._proc   = None
        self._outdir = None
        self._lock   = threading.Lock()
        self._key    = None        # (model_path, length_scale, sentence_silence)
        self._env    = None

    def _build_env(self):
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"]  = PIPER_DIR + ":" + env.get("LD_LIBRARY_PATH", "")
        env["ESPEAK_DATA_PATH"] = os.path.join(PIPER_DIR, "espeak-ng-data")
        return env

    def _alive(self):
        return self._proc is not None and self._proc.poll() is None

    def _start(self, model, length_scale, sentence_silence):
        self._stop()
        make_voice_config_compatible(model + ".json")
        self._outdir = tempfile.mkdtemp(prefix="voxfox_piper_",
                                        dir=ram_tmpdir())
        key = (model, length_scale, sentence_silence)
        cmd = [
            PIPER_BIN,
            "--model",            model,
            "--output_dir",       self._outdir,
            "--length_scale",     str(length_scale),
            "--sentence_silence", str(sentence_silence),
            "--json-input",
            "--quiet",
        ]
        try:
            self._proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=self._open_stderr(),
                env=self._env or self._build_env(),
            )
            self._key = key
            log.debug(f"Piper server started (model={os.path.basename(model)})")
        except Exception as e:
            log.error(f"Piper server start failed: {e}")
            self._proc = None
            if self._outdir:
                try:
                    import shutil; shutil.rmtree(self._outdir, ignore_errors=True)
                except Exception:
                    pass
                self._outdir = None

    def _stop(self):
        if self._proc is not None:
            try:
                self._proc.stdin.close()
            except Exception:
                pass
            try:
                self._proc.terminate()
                self._proc.wait(timeout=2)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None
            self._key  = None
        if self._outdir:
            try:
                import shutil; shutil.rmtree(self._outdir, ignore_errors=True)
            except Exception:
                pass
            self._outdir = None

    def _open_stderr(self):
        """Piper's error output goes to a file next to its wavs, so a voice it
        cannot load ends up in the log instead of nowhere."""
        try:
            return open(os.path.join(self._outdir, "piper-stderr.txt"), "wb")
        except Exception:
            return subprocess.DEVNULL

    def _log_stderr(self, why):
        """Log the last lines Piper wrote to stderr, with the reason."""
        tail = ""
        try:
            with open(os.path.join(self._outdir or "", "piper-stderr.txt"),
                      "rb") as f:
                tail = f.read()[-1500:].decode("utf-8", "replace").strip()
        except Exception:
            pass
        log.error(f"Piper: {why}" + (f": {tail}" if tail else ""))

    def synth(self, text, model, length_scale, sentence_silence, stop_evt=None):
        """Synthesise `text` and return a WAV path (caller must delete it),
        or None on failure. Restarts Piper if the key changed or it crashed.
        Returns None immediately if stop_evt is set."""
        if stop_evt and stop_evt.is_set():
            return None
        key = (model, round(length_scale, 4), round(sentence_silence, 2))
        with self._lock:
            if self._key != key or not self._alive():
                self._env = self._build_env()
                self._start(model, round(length_scale, 4), round(sentence_silence, 2))
            if not self._alive():
                return None          # start failed
            import json as _json
            payload = _json.dumps({"text": text}) + "\n"
            try:
                self._proc.stdin.write(payload.encode("utf-8"))
                self._proc.stdin.flush()
            except OSError as e:
                self._log_stderr(f"could not take text ({e})")
                self._stop()
                return None
            # Read the filename Piper writes to stdout when done
            try:
                line = self._proc.stdout.readline()
            except OSError as e:
                log.debug(f"Piper stdout read failed: {e}")
                self._stop()
                return None
            if not line:
                self._log_stderr("stopped without making speech")
                self._stop()
                return None
            wav_path = line.decode("utf-8", errors="replace").strip()
            if not wav_path:
                # Piper sometimes writes extra blank lines; try one more
                try:
                    line = self._proc.stdout.readline()
                    wav_path = line.decode("utf-8", errors="replace").strip()
                except Exception:
                    pass
            if not wav_path or not os.path.isfile(wav_path):
                log.debug(f"Piper returned bad path: {wav_path!r}")
                return None
            if os.path.getsize(wav_path) < 100:
                try:
                    os.unlink(wav_path)
                except Exception:
                    pass
                return None
        return wav_path

    def shutdown(self):
        """Clean up on VoxFox exit."""
        with self._lock:
            self._stop()


# ── Piper in-process: onnxruntime with few threads ───────────────────────────
#
# The Piper 1.2.0 engine runs the voice with onnxruntime 1.14, pinned to every
# core of the machine, with threads that wait actively. On processors with
# fast and slow cores mixed (most laptops since 2022) that means 500 to
# 1000% CPU while speaking, and slower speech than one core would give.
# Measured on a 14-core laptop, the same voice in a current onnxruntime:
# all cores 1.1 s at 1200% CPU, 2 threads 1.45 s at 180% CPU, for 53 s of
# speech. So when the Python onnxruntime is installed, VoxFox runs the voice
# itself with a few threads that rest while they wait. The words are still
# turned into sounds (phonemes) by Piper's own espeak-ng, through the
# piper_phonemize tool that comes with the Piper engine. Without onnxruntime,
# or when anything here fails, the Piper engine is used as before.

PHONEMIZE_BIN = os.path.join(PIPER_DIR, "piper_phonemize")
_MAX_WAV = 32767.0


def piper_threads():
    """How many threads the voice may use: VOXFOX_PIPER_THREADS, else 2
    (1 on machines with fewer than 4 cores)."""
    try:
        n = int(os.environ.get("VOXFOX_PIPER_THREADS", "0"))
        if n > 0:
            return n
    except ValueError:
        pass
    return 2 if (os.cpu_count() or 1) >= 4 else 1


class _OrtPiper:
    """Synthesise Piper voices with onnxruntime inside VoxFox."""

    def __init__(self):
        self._lock = threading.Lock()
        self._model = None
        self._session = None
        self._cfg = None
        self._outdir = None
        self.ok = None              # None: not tried yet; False: unusable

    def available(self):
        if self.ok is False:
            return False
        if not os.path.isfile(PHONEMIZE_BIN):
            return False
        try:
            import onnxruntime  # noqa: F401
            import numpy  # noqa: F401
        except Exception:
            self.ok = False
            return False
        return True

    def _load(self, model):
        if self._model == model and self._session is not None:
            return
        import onnxruntime as ort
        with open(model + ".json", encoding="utf-8") as f:
            cfg = json.load(f)
        if cfg.get("phoneme_type", "espeak") != "espeak":
            raise RuntimeError("voice does not use espeak phonemes")
        o = ort.SessionOptions()
        o.intra_op_num_threads = piper_threads()
        o.inter_op_num_threads = 1
        o.add_session_config_entry("session.intra_op.allow_spinning", "0")
        o.add_session_config_entry("session.inter_op.allow_spinning", "0")
        self._session = ort.InferenceSession(
            model, o, providers=["CPUExecutionProvider"])
        self._cfg = cfg
        self._model = model
        log.debug(f"Piper (onnxruntime {ort.__version__}, "
                  f"{o.intra_op_num_threads} threads): {os.path.basename(model)}")

    def _sentences(self, text):
        """Phoneme id lists, one per sentence, from piper_phonemize."""
        voice = (self._cfg.get("espeak") or {}).get("voice") or "en-us"
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"] = PIPER_DIR + ":" + env.get("LD_LIBRARY_PATH", "")
        r = subprocess.run(
            [PHONEMIZE_BIN, "-l", voice,
             "--espeak_data", os.path.join(PIPER_DIR, "espeak-ng-data"),
             "--allow_missing_phonemes"],
            input=" ".join(text.split()).encode("utf-8"),
            capture_output=True, env=env, timeout=60)
        if r.returncode != 0:
            raise RuntimeError("piper_phonemize: "
                               + r.stderr.decode("utf-8", "replace")[-300:])
        ids = []
        for line in r.stdout.decode("utf-8", "replace").splitlines():
            line = line.strip()
            if line:
                ids += json.loads(line).get("phoneme_ids", [])
        # One list per sentence: each runs from BOS (1) to EOS (2).
        out, cur = [], []
        for i in ids:
            cur.append(i)
            if i == 2:
                if len(cur) > 3:
                    out.append(cur)
                cur = []
        if len(cur) > 3:
            out.append(cur + [2])
        n = self._cfg.get("num_symbols")
        if n and any(i >= n for s in out for i in s):
            raise RuntimeError("phoneme ids do not fit this voice")
        return out

    def synth(self, text, model, length_scale, sentence_silence, stop_evt=None):
        import numpy as np
        import wave
        with self._lock:
            self._load(model)
            sentences = self._sentences(text)
            if not sentences:
                return None
            inf = self._cfg.get("inference") or {}
            rate = int((self._cfg.get("audio") or {}).get("sample_rate", 22050))
            scales = np.array([float(inf.get("noise_scale", 0.667)),
                               float(length_scale),
                               float(inf.get("noise_w", 0.8))], dtype=np.float32)
            names = {i.name for i in self._session.get_inputs()}
            silence = np.zeros(int(rate * sentence_silence), dtype=np.int16)
            parts = []
            for ids in sentences:
                if stop_evt and stop_evt.is_set():
                    return None
                feed = {"input": np.array([ids], dtype=np.int64),
                        "input_lengths": np.array([len(ids)], dtype=np.int64),
                        "scales": scales}
                if "sid" in names:
                    feed["sid"] = np.array([0], dtype=np.int64)
                audio = self._session.run(None, feed)[0].squeeze().astype(np.float32)
                # Like Piper: scale each sentence to fill the range.
                peak = max(0.01, float(np.max(np.abs(audio))) if audio.size else 0.0)
                pcm = np.clip(audio * (_MAX_WAV / peak), -_MAX_WAV, _MAX_WAV).astype(np.int16)
                parts += [pcm, silence]
            if self._outdir is None or not os.path.isdir(self._outdir):
                self._outdir = tempfile.mkdtemp(prefix="voxfox_piper_", dir=ram_tmpdir())
            fd, path = tempfile.mkstemp(suffix=".wav", dir=self._outdir)
            os.close(fd)
            with wave.open(path, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(np.concatenate(parts).tobytes())
            return path

    def shutdown(self):
        with self._lock:
            self._session = None
            self._model = None
            if self._outdir:
                import shutil
                shutil.rmtree(self._outdir, ignore_errors=True)
                self._outdir = None


class _PiperChooser:
    """Uses onnxruntime when it can, and the Piper engine otherwise."""

    def __init__(self):
        self.ort = _OrtPiper()
        self.engine = _PiperServer()

    def synth(self, text, model, length_scale, sentence_silence, stop_evt=None):
        if stop_evt and stop_evt.is_set():
            return None
        if self.ort.available():
            make_voice_config_compatible(model + ".json")
            try:
                path = self.ort.synth(text, model, length_scale,
                                      sentence_silence, stop_evt)
                self.ort.ok = True
                return path
            except Exception as e:
                log.warning(f"Piper via onnxruntime failed, using the Piper "
                            f"engine: {e}")
                if self.ort.ok is None:
                    self.ort.ok = False     # never worked here: stop trying
        return self.engine.synth(text, model, length_scale, sentence_silence,
                                 stop_evt)

    def shutdown(self):
        self.ort.shutdown()
        self.engine.shutdown()


piper_server = _PiperChooser()


def shutdown_piper():
    """Shut down the persistent Piper server (call on VoxFox exit)."""
    piper_server.shutdown()


__all__ = [
    "make_voice_config_compatible",
    "piper_threads",
    "piper_server",
    "shutdown_piper",
]
