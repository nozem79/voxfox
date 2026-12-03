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


"""voxfox_core.state — Persistent state and history (load/save, atomic writes, migration)."""

import copy, json, os, tempfile, threading, time
from .touchbutton import DEFAULT_TOUCH_BUTTON, normalize_touch_button
from .common import HISTORY_FILE, HISTORY_SIZE, LEGACY_HISTORY_FILE, LEGACY_STATE_FILE, LEGACY_TK_STATE_FILE, STATE_FILE, log, set_language, ui_code_for_piper_lang, detect_system_piper_lang, DEFAULT_VOICE_FOR_LANG, DEFAULT_SPEED_FOR_LANG, DEFAULT_PITCH_FOR_LANG, PIPER_LANG_TO_CODE, app



# ── Default state ─────────────────────────────────────────────────────────────
DEFAULT_STATE = {
    "slot1": {"lang": "English", "voice": "en_GB-alba-medium", "speed": 1.0, "pitch": 0.0,
              "engine": "piper", "sd_module": "", "sd_voice": ""},
    "slot2": {"lang": "Dutch",   "voice": "nl_NL-alex-medium", "speed": 1.10, "pitch": -2.0,
              "engine": "piper", "sd_module": "", "sd_voice": ""},
    "active_slot": "slot1",
    "color_scheme": "system",
    "ui_view": "both",         # toolbar buttons: icons / both / text
    "ui_orientation": "horizontal",  # toolbar layout: horizontal / vertical
    "live_font_px": 22,        # live transcription text size
    "live_sensitivity": "high",  # live transcription speech detection
    # "Type and speak" window (6.1): text size, options, recent sentences.
    "type_font_px": 26,
    "type_clear_after": False,   # empty the box after speaking
    "type_echo_words": False,    # say each word as it is typed
    "type_recent": [],           # last sentences spoken there, newest first
    "type_tiles_on": False,      # show the tile board
    "type_tile_say": True,       # say a tile when it is pressed
    "type_tiles": {},            # own boards per language code; absent = ready-made
    "type_image_dir": None,      # folder with tile pictures; None = not chosen yet
    "type_last_picture_dir": None,  # where the last tile picture was chosen from
    "type_icons_added": [],      # boards that got the 6.2 pictograms (once per language)
    "whisper": {
        "model": "small",          # tiny / base / small / medium / large-v3 / parakeet-v3
        "engine": "voxfox",        # "voxfox" (own model) | "myna" (Ubuntu's Myna, 6.3)
        "mic_id": "",              # PulseAudio source name; "" = system default
        "confirm_before_typing": False,  # ask before typing transcription
        # Safety cap (seconds): recording auto-stops after this long even
        # if never manually stopped. Mirrors stt.WHISPER_MAX_SECONDS.
        "max_record_seconds": 120,
        # Remote API support. When backend == "remote", transcription is sent
        # to an OpenAI-compatible /v1/audio/transcriptions endpoint instead
        # of running locally. If the remote call fails (network, auth, 5xx),
        # we fall back to the local model so a dictation never silently
        # drops. The remote_* fields are ignored when backend == "local".
        "backend":        "local",   # "local" | "remote"
        "remote_url":     "",        # base URL, e.g. "http://gpu-box:8000/v1"
        "remote_model":   "Systran/faster-whisper-large-v3",
        "remote_api_key": "",        # optional; sent as "Authorization: Bearer ..."
    },
    # Join lines that are merely word-wrapped (OCR output, copied PDF text) into
    # flowing paragraphs before reading, so TTS only pauses at real paragraphs.
    "merge_lines": True,
    # Read a text with the slot (1 or 2) whose language it is in. Needs the
    # optional python3-langdetect; see voxfox_core.langpick.
    "auto_language": False,
    # Per-language pronunciation dictionary: { piper_language_name: {word: respelling} }.
    # Applied to text before it is sent to Piper TTS.
    "pronunciations": {},
    # ui_lang is kept here for backwards-compat with older state files,
    # but is now derived from slot1["lang"] at runtime and ignored on load.
    "ui_lang": "en",
    # Last on-screen window position [x, y], saved on close and restored on
    # the next start. Needs an X server: a real X11 session, or a Wayland
    # session running with the X11 backend (see always_on_top).
    "win_pos": None,
    # Keep the window above other windows. On Wayland this also makes
    # VoxFox start as an XWayland client, since Wayland itself has no
    # always-on-top protocol. Read once, at startup.
    "always_on_top": True,
    # Where OCR documents are stored. None means the default location
    # (a VoxFox folder inside the user's Documents folder).
    "docs_dir": None,
    # Set once the default desktop shortcuts (Super+Z/X/C/W/A) have been
    # registered, so user edits/removals in the system settings stick.
    "shortcuts_installed": False,
    # Which numeric custom slots (customN) VoxFox owns in each desktop's
    # keybinding list, keyed by action ("read"/"stop"/"voice"/"whisper"/"ocr").
    # Tracked by slot rather than by a fixed name so the desktop's custom-list
    # stays a clean numeric sequence — Cinnamon's "Add custom shortcut" button
    # breaks when the list contains non-numeric names. Empty until installed.
    "cinnamon_shortcut_slots": {},
    "gnome_shortcut_slots": {},
    # One-time flag: set once the 2.0.8 numeric-slot migration has run, so
    # upgraders from <= 2.0.7 (who have non-numeric voxfox-* entries that jam
    # Cinnamon's add-shortcut button) get migrated exactly once on first start.
    "shortcuts_slot_migrated": False,
    # 3.0 modular toolbar: the user's chosen visibility and order for the seven
    # front-end buttons, plus the global UI scale (75/100/125). The list of
    # buttons that actually exist lives in the GTK layer; here we store only the
    # user's choices. "version" allows future layout migrations. An empty
    # "buttons" list means "not customised yet" — reconcile_toolbar_layout()
    # fills it from the app's default order on load.
    "ui_layout": {"version": 1, "scale": 100, "buttons": []},
    # 3.3 custom shortcuts: the user's chosen key binding per VoxFox action,
    # as accelerator strings ("<Super>z"). Empty/missing means "use the built-in
    # default" (see SHORTCUT_ACTIONS in the GTK layer). Shortcuts are no longer
    # auto-installed; the user picks keys and installs them from the settings.
    "shortcut_bindings": {},
    # Experimental "read web page" (webread.py): stage 2 (Ollama) is off by
    # default; mode is "filter" (keep original sentences) or "summary".
    "webread": {
        "use_ollama": False,
        "mode": "filter",
        "url": "http://localhost:11434",
        "model": "llama3.2",
        "api_key": "",
    },
    # 6.3: the floating touch button (see touchbutton.py). Off by default.
    "touch_button": copy.deepcopy(DEFAULT_TOUCH_BUTTON),
    # 4.0 translate & read: translate the selection into the UI language
    # via any OpenAI-compatible endpoint (local Ollama or a remote API),
    # then speak it with the Slot 1 voice.
    "translate": {
        "url":     "http://localhost:11434/v1",
        "model":   "llama3.2",
        "api_key": "",
    },
}


def fresh_state():
    """A brand-new state for a first install, with Slot 1 seeded from the
    system language when we recognise it. A Dutch system therefore starts in
    Dutch (UI + first voice) instead of always defaulting to English; Slot 2
    becomes English so there's always a second language to switch to (or Dutch
    if the system itself is English). Unknown system languages keep the English
    default unchanged."""
    s = copy.deepcopy(DEFAULT_STATE)
    try:
        lang = detect_system_piper_lang()
        if lang:
            s["slot1"] = {"lang": lang,
                          "voice": DEFAULT_VOICE_FOR_LANG.get(lang, ""),
                          "speed": DEFAULT_SPEED_FOR_LANG.get(lang, 1.0),
                          "pitch": DEFAULT_PITCH_FOR_LANG.get(lang, 0.0),
                          "engine": "piper", "sd_module": "", "sd_voice": ""}
            second = "English" if lang != "English" else "Dutch"
            s["slot2"] = {"lang": second,
                          "voice": DEFAULT_VOICE_FOR_LANG.get(second, ""),
                          "speed": DEFAULT_SPEED_FOR_LANG.get(second, 1.0),
                          "pitch": DEFAULT_PITCH_FOR_LANG.get(second, 0.0),
                          "engine": "piper", "sd_module": "", "sd_voice": ""}
            log.info(f"Fresh install: seeded Slot 1 from system language ({lang})")
    except Exception as e:
        log.debug(f"system language detection skipped: {e}")
    return s


def load_state():
    # init_storage() copies any legacy file to STATE_FILE on startup; this
    # read-only fallback keeps load_state() correct even if called on its own.
    path = STATE_FILE
    if not os.path.isfile(path):
        for old in (LEGACY_STATE_FILE, LEGACY_TK_STATE_FILE):
            if os.path.isfile(old):
                path = old
                break
    # True fresh install: no state file anywhere. Seed from the system language
    # so a Dutch desktop starts in Dutch instead of defaulting to English.
    if not os.path.isfile(path):
        s = fresh_state()
        set_language(ui_code_for_piper_lang(s["slot1"].get("lang", "")))
        return s
    try:
        with open(path, encoding="utf-8") as f:
            s = json.load(f)
            if not isinstance(s, dict):
                raise ValueError("state root is not an object")
            # Normalise section types: when a single section is corrupted
            # (wrong type), replace just that section with its default rather
            # than discarding every setting the user has.
            for sect in ("slot1", "slot2", "whisper", "webread", "translate",
                         "ui_layout",
                         "pronunciations", "shortcut_bindings",
                         "cinnamon_shortcut_slots", "gnome_shortcut_slots"):
                if sect in s and not isinstance(s[sect], dict):
                    s[sect] = copy.deepcopy(DEFAULT_STATE.get(sect, {}))
            for slot in ["slot1", "slot2"]:
                if slot not in s:
                    s[slot] = copy.deepcopy(DEFAULT_STATE[slot])
                s[slot].setdefault("speed", 1.0)
                s[slot].setdefault("pitch", 0.0)
                s[slot].setdefault("lang", "")
                # 6.0: speech engine per slot. Piper unless the user chose
                # speech-dispatcher; anything unknown falls back to Piper.
                if s[slot].get("engine") not in ("piper", "speechd"):
                    s[slot]["engine"] = "piper"
                s[slot].setdefault("sd_module", "")
                s[slot].setdefault("sd_voice", "")
            # Whisper config (added later; fill in for old state files)
            w = s.setdefault("whisper", {})
            w.setdefault("model",   DEFAULT_STATE["whisper"]["model"])
            w.setdefault("mic_id",  DEFAULT_STATE["whisper"]["mic_id"])
            w.setdefault("confirm_before_typing",
                         DEFAULT_STATE["whisper"]["confirm_before_typing"])
            w.setdefault("max_record_seconds",
                         DEFAULT_STATE["whisper"]["max_record_seconds"])
            s.setdefault("merge_lines",  DEFAULT_STATE["merge_lines"])
            s["auto_language"] = bool(s.get("auto_language", False))
            s.setdefault("pronunciations", {})
            s.setdefault("win_pos", None)
            # 5.0: stay-on-top and the document library.
            s.setdefault("always_on_top", DEFAULT_STATE["always_on_top"])
            # 6.0: light / dark / follow the desktop.
            if s.get("color_scheme") not in ("system", "light", "dark"):
                s["color_scheme"] = "system"
            s.setdefault("docs_dir", DEFAULT_STATE["docs_dir"])
            s.setdefault("shortcuts_installed", False)
            s.setdefault("cinnamon_shortcut_slots", {})
            s.setdefault("gnome_shortcut_slots", {})
            s.setdefault("shortcuts_slot_migrated", False)
            s.setdefault("ui_layout",
                         copy.deepcopy(DEFAULT_STATE["ui_layout"]))
            s.setdefault("shortcut_bindings", {})
            s.setdefault("webread",
                         copy.deepcopy(DEFAULT_STATE["webread"]))
            for k, v in DEFAULT_STATE["webread"].items():
                s["webread"].setdefault(k, v)
            s["touch_button"] = normalize_touch_button(s.get("touch_button"))
            s.setdefault("translate",
                         copy.deepcopy(DEFAULT_STATE["translate"]))
            for k, v in DEFAULT_STATE["translate"].items():
                s["translate"].setdefault(k, v)
            # UI language now follows Slot 1 automatically (the ui_lang field
            # in the state file is ignored — kept around only so older state
            # files don't crash).
            ui_code = ui_code_for_piper_lang(s["slot1"].get("lang", ""))
            set_language(ui_code)
            return s
    except Exception as e:
        log.error(f"Could not load settings from {path}: {e}")
        try:
            bad = path + ".bad"
            os.replace(path, bad)
            log.error(f"Saved the unreadable file as {bad} for inspection; "
                     f"starting with default settings instead.")
        except OSError as rename_err:
            log.warning(f"Could not preserve the broken settings file: "
                       f"{rename_err}")
        s = fresh_state()
        ui_code = ui_code_for_piper_lang(s["slot1"].get("lang", ""))
        set_language(ui_code)
        return s


def atomic_write_json(path, obj, mode=0o600):
    """Write JSON to `path` atomically and with restricted permissions.

    Writes to a uniquely-named temp file in the same directory, fsyncs it,
    sets the file mode, then os.replace()s it over the target. os.replace
    is atomic within one filesystem, so a crash or full disk mid-write
    leaves the previous file intact instead of a truncated/corrupt one.

    The 0o600 default keeps files that may contain private text (read/
    dictation history) or secrets (the remote Whisper API key) readable
    only by the owner — a plain open() would inherit the umask (often
    world-readable 0o644).
    """
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(obj, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        # Best-effort: some filesystems (e.g. FAT32/exFAT on removable media)
        # don't support Unix permissions and chmod can raise EPERM there. The
        # restricted mode is a hardening nicety, not a requirement — never let
        # it block the save.
        try:
            os.chmod(tmp, mode)
        except OSError:
            pass
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def save_state(state):
    atomic_write_json(STATE_FILE, state, mode=0o600)


def load_history():
    """Return list of {kind, text, ts} dicts, newest first. A damaged or
    hand-edited file gives what is still usable, never an error."""
    path = HISTORY_FILE if os.path.isfile(HISTORY_FILE) else LEGACY_HISTORY_FILE
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    return [x for x in data if isinstance(x, dict)
            and isinstance(x.get("text"), str)]


def save_history(items):
    try:
        atomic_write_json(HISTORY_FILE, items, mode=0o600)
    except Exception as e:
        log.warning(f"Could not save history: {e}")


# Reading, dictation and Type and speak can add to the history from
# different threads; one at a time, so no entry is lost.
_history_lock = threading.Lock()


def add_history(kind, text):
    """Prepend a {read,dictate,translate,type} item. Returns the new list (capped at HISTORY_SIZE)."""
    with _history_lock:
        return _add_history(kind, text)


def clear_type_history(texts=()):
    """Remove what Type and speak put in the history: every "type" entry,
    and "read" entries with one of `texts` (6.1 stored those as "read").
    Returns the new list."""
    texts = {t for t in texts if isinstance(t, str)}
    with _history_lock:
        items = load_history()
        kept = [i for i in items
                if i.get("kind") != "type"
                and not (i.get("kind") == "read" and i.get("text") in texts)]
        if len(kept) != len(items):
            save_history(kept)
        return kept


def _add_history(kind, text):
    if not text or not text.strip():
        return load_history()
    items = load_history()
    # Drop an immediate duplicate (same kind + same text as the most recent entry).
    if items and items[0].get("text") == text and items[0].get("kind") == kind:
        return items
    items.insert(0, {"kind": kind, "text": text, "ts": int(time.time())})
    items = items[:HISTORY_SIZE]
    save_history(items)
    return items


# ── 3.0 modular toolbar: UI scale + button-layout reconciliation ──────────

UI_SCALES = (75, 100, 125)
DEFAULT_UI_SCALE = 100


def _snap_scale(value):
    """Clamp an arbitrary UI scale to the nearest supported step (75/100/125).
    Junk or missing values fall back to 100."""
    try:
        v = int(value)
    except (TypeError, ValueError):
        return DEFAULT_UI_SCALE
    return min(UI_SCALES, key=lambda s: abs(s - v))


def reconcile_toolbar_layout(layout, default_order, default_hidden=()):
    """Reconcile a stored ui_layout against the buttons the app actually has.

    Drops stored buttons whose id no longer exists (removed in an update),
    appends buttons that are new in this version (at the end, since the user
    may have reordered), keeps the user's order and per-button visibility for
    everything known, and snaps the UI scale to a supported step.

    `default_order` is the canonical id order (the GTK layer's TOOLBAR_IDS).
    This function is deliberately UI-agnostic — it knows no button names, only
    the id list it is handed — so voxfox_core stays free of UI specifics. It
    never mutates the input and always returns a fresh, valid layout dict."""
    layout = layout or {}
    valid = set(default_order)

    stored, order = {}, []
    for entry in layout.get("buttons", []):
        if not isinstance(entry, dict):
            continue
        bid = entry.get("id")
        if bid in valid and bid not in stored:
            stored[bid] = bool(entry.get("visible", True))
            order.append(bid)

    for bid in default_order:          # buttons new in this version: append
        if bid not in stored:
            # Optional buttons (default_hidden) start invisible; the user
            # switches them on under Settings -> Interface.
            stored[bid] = bid not in default_hidden
            order.append(bid)

    return {
        "version": 1,
        "scale": _snap_scale(layout.get("scale", DEFAULT_UI_SCALE)),
        "buttons": [{"id": b, "visible": stored[b]} for b in order],
    }


# ── Pronunciation dictionary files ───────────────────────────────────────────
# Shareable dictionaries: a JSON file with the language and the word→respelling
# rules. Users export/import these under Settings → Pronunciation; community
# dictionaries collected via voxfox.nl ship with the package in
# /usr/share/voxfox/dicts and can be merged with one click.

DICT_FORMAT = 1


def system_dicts_dir():
    """Directory holding the bundled pronunciation dictionaries, or None.
    Installed packages ship them in /usr/share/voxfox/dicts; a development
    checkout falls back to the repo's dicts/ folder (next to locales/)."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in ("/usr/share/voxfox/dicts",
                 os.path.join(here, "..", "..", "dicts")):
        if os.path.isdir(cand):
            return os.path.abspath(cand)
    return None


def load_dict_file(path):
    """Read a VoxFox dictionary file. Returns (language, rules); language may
    be "" when the file doesn't name one. Raises ValueError for files that are
    not VoxFox dictionaries, so callers can show a friendly message."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("rules"), dict):
        raise ValueError("not a VoxFox dictionary file")
    rules = {}
    for k, v in data["rules"].items():
        k, v = str(k).strip(), str(v).strip()
        if k and v:
            rules[k] = v
    meta = data.get("_meta") or {}
    language = str(meta.get("language") or "").strip()
    return language, rules


def load_builtin_pronunciations():
    """Scan the bundled dicts/ directory (community submissions merged via
    packaging/merge_dict.py) and install every dictionary found as always-on
    default pronunciations, applied automatically before speech the same way
    a user's own rules are -- but never written into the user's own state and
    never listed under Settings -> Pronunciation, so that list doesn't grow
    into the hundreds as more community words get merged in over time. A
    user's own rule for the same word still overrides the built-in one (see
    AppState.pron_for()). A malformed dictionary file is logged and skipped,
    the same way load_translations() skips a broken locale.
    """
    d = system_dicts_dir()
    mapping = {}
    if d and os.path.isdir(d):
        code_to_lang = {code: name for name, code in PIPER_LANG_TO_CODE.items()}
        for fname in sorted(os.listdir(d)):
            if not fname.endswith(".json"):
                continue
            path = os.path.join(d, fname)
            try:
                language, rules = load_dict_file(path)
            except Exception as e:
                log.warning(f"Could not load bundled dictionary {fname}: {e}")
                continue
            if not language:
                language = code_to_lang.get(os.path.splitext(fname)[0], "")
            if not language or not rules:
                continue
            mapping.setdefault(language, {}).update(rules)
    app.set_builtin_pronunciations(mapping)
    return mapping


def save_dict_file(path, language, rules):
    """Write a dictionary file (sorted, human-editable)."""
    data = {
        "_meta": {"format": DICT_FORMAT, "language": language,
                  "generator": "VoxFox"},
        "rules": dict(sorted(rules.items(), key=lambda kv: kv[0].lower())),
    }
    atomic_write_json(path, data)


__all__ = [
    "DEFAULT_STATE",
    "load_state",
    "atomic_write_json",
    "save_state",
    "load_history",
    "save_history",
    "add_history", "clear_type_history",
    "UI_SCALES",
    "DEFAULT_UI_SCALE",
    "reconcile_toolbar_layout",
    "DICT_FORMAT",
    "system_dicts_dir",
    "load_dict_file",
    "save_dict_file",
    "load_builtin_pronunciations",
]
