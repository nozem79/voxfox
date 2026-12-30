# VoxFox (GTK4 / Debian package)

VoxFox is a screen reader and dictation tool for Linux. It reads selected text
aloud with Piper voices, transcribes speech to text with Whisper, and can OCR a
file or a selected screen region and read the result. Every action is also a
command-line call, so each button can be bound to a global keyboard shortcut.

This document covers VoxFox **installed from the `.deb` package**: it installs
system-wide via `apt`.

## Installation

```bash
sudo apt install ./voxfox_*_all.deb
```

`apt` pulls in the dependencies automatically. Then launch VoxFox from the
application menu, or run `voxfox` in a terminal.

> If you install from your home folder you may see a notice that the download
> "is performed by root and not sandboxed, because `_apt` could not access the
> file". This is harmless — the install still completes. To avoid it, install
> from a world-readable path, e.g. `sudo cp voxfox_*_all.deb /tmp/ && sudo
> apt install /tmp/voxfox_*_all.deb`.

### What the package installs

The `.deb` only installs the program itself (to `/usr/lib/voxfox`, with a
launcher at `/usr/bin/voxfox`, a desktop entry, an icon and the translations).
The heavier, per-user components are fetched on first run — see Setup.

## First-time setup

Piper (the TTS engine and its voices), `faster-whisper` (dictation) and
`pytesseract` (optional OCR helper) are **not** Debian packages, so they are
installed per user. On first launch, if Piper is missing, the window shows a
banner:

> Piper TTS is not installed yet. **[Install now]**

Click it, or run the same thing headless:

```bash
voxfox --setup
```

This downloads the Piper engine for your CPU architecture, two default voices
(`en_GB-alba-medium` and `nl_NL-pim-medium`) into `~/.piper`, and installs
`faster-whisper` and `pytesseract` with pip. It is safe to re-run, and is also
available from *Setup assistant…* in the menu.

> Setup needs `python3-pip` (a recommended dependency). OCR works even without
> `pytesseract` because VoxFox falls back to the `tesseract` command line.

## The window

The title bar shows the program name, with one **Menu** button (three lines)
on the right: *Settings*, *Type and speak*, *Library*, *History*, *Live
transcription*, *Setup assistant…*, *About VoxFox* and *Quit*. Two rows of
buttons:

- **Row 1:** Read · Stop · Dictate · Mouse
- **Row 2:** Screen · File · NL/EN (the language switcher)

*Pause*, *Translate* and *Type* start hidden; switch them on under
**Settings → Appearance → Buttons**. While VoxFox is reading, **Read** turns
into **Pause** / **Resume**.

A status line appears below the buttons while something is happening and hides
itself again when idle. It is marked as a live region, so a screen reader
announces messages such as "Reading…" automatically. While a Whisper model or a
Piper voice is downloading, a progress bar appears just below the status line so
you can see how far along the download is.

**Settings** is a list of sections: Language 1, Language 2, Pronunciation,
Dictation, Translation and AI, Shortcuts, Appearance (size, light or dark,
buttons) and General.

## Reading text aloud

Select text in any application, then press **Read** (or run `voxfox --read`).
VoxFox speaks it with the active slot's voice. **Stop** halts playback;
**Pause** pauses and resumes.

## Two language slots

VoxFox keeps two voice/language slots so you can switch between, say, Dutch and
English quickly. The **NL/EN** button (and `voxfox --toggle-slot`) switches the
active slot. Each slot's language, voice and speed are configured under
**Settings**. Changing slot 1's language also re-renders the whole
interface in that language immediately.

## History

VoxFox keeps your last 20 read and dictated items. Open **Menu → History** to
see them: each entry can be read again (▶) or copied to the clipboard so you can
paste it wherever you like. **Clear all** empties the list.

## Speech engine

Each language slot uses **Piper** (built in, the default) or
**Speech-dispatcher**, which gives VoxFox the voices of other programs such as
espeak-ng, RHVoice or Voxin (install `python3-speechd`). Every slot has a
preview: type a sentence and press **Play**.

## Type and speak

**Menu → Type and speak** opens a window where you type a text and VoxFox says
it: press **Enter**, or **Speak**. Shift+Enter starts a new line, Escape stops.
The last 10 sentences stay under *Said earlier*; click one to say it again.
**Clear list** removes them from there and from History.

Switch on **Tiles** to get a board of word and sentence tiles: press *Ik*,
*heb*, *dorst* and VoxFox says "Ik heb dorst". There are ready-made tiles for
Dutch, English, German, French and Spanish, each with a pictogram; under **Change tiles** you change,
move, remove or add tiles, and give them a picture (left, right or above the
text, at most 50 kB, scaled down automatically). **F11** (or the button top
right) makes the window full screen; the main VoxFox window is then minimised.

## Pronunciation dictionary

VoxFox can re-spell words before they are spoken — handy for names,
abbreviations and loanwords the voice gets wrong. Open **Settings →
Pronunciation**; it edits the dictionary for slot 1's language. Add rules as
*word → pronounce as* (e.g. `VoxFox → Voks-foks`, `GUI → goo-ee`) and use
**Test** to hear them. Matching is whole-word and case-insensitive, and the
rules apply to everything spoken in that language (Read, Mouse, OCR).

## Reading wrapped text, and Settings → General

When you read OCR output or text you've selected (for instance copied from a
PDF), VoxFox joins lines that are only word-wrapped into proper paragraphs, so
it no longer pauses in the middle of a sentence. Toggle this under
**Settings → General** ("Merge wrapped lines into paragraphs") — turn it off to
read every line on its own (handy for lists or code). General also has
**Import / Export settings** to back up or move your configuration, and the
folders for documents and tile pictures.

## Dictation (speech to text)

Press **Dictate** (or `voxfox --whisper-toggle`) to start recording; the
button turns red and is called **Stop**; press it to stop. VoxFox transcribes
the audio and types the result into the focused application. Under
**Settings → Dictation** you can choose the model, the
microphone, and whether to confirm the text before it is typed.

### Local vs. remote (API)

- **Local** runs Whisper on your machine via `faster-whisper`. Pick a model
  (`tiny` → `large-v3`) and use the download button to fetch it ahead of time;
  larger models are more accurate but slower and bigger.
  `parakeet-v3` (NVIDIA Parakeet, since 6.3) is almost as accurate as
  `large-v3` and fast without a graphics card; 25 European languages, about
  670 MB. It needs `onnx-asr`, which **Install speech recognition** installs.
- **Remote API** sends the audio to an OpenAI-compatible transcription endpoint.
  Fill in the URL, model and (optional) API key, then use **Test connection**.

### Myna

On Ubuntu with [Myna](https://github.com/canonical/myna) running, choose
**Speech recognition: Myna** under Settings → Dictation. Dictate then starts
and stops Myna, which records, recognises and types the text itself. When
Myna is not running, VoxFox uses its own model.

### GPU acceleration

Whisper can use an NVIDIA GPU. Under **Settings → Dictation → Advanced → Compute**:

- **Auto** (default) uses the GPU when a CUDA runtime is detected, otherwise the
  CPU. If GPU initialisation fails it falls back to the CPU automatically.
- **CPU** / **GPU** force a choice.

A GPU mainly helps the larger models. It needs the NVIDIA driver plus the CUDA
runtime, cuBLAS and cuDNN, which are not shipped with the package. The simplest
way to get the libraries is via pip:

```bash
pip install --user nvidia-cublas-cu12 nvidia-cudnn-cu12
```

Older Pascal cards (e.g. the Tesla P40, compute capability 6.1) cannot do
efficient float16 — VoxFox detects this and uses `int8` on such GPUs
automatically (float16 would crash or be very slow). int8 has negligible impact
on accuracy. Volta and newer cards use float16. Piper TTS uses the bundled CPU
build — it is already faster than real time, so there is no GPU build for it.

## OCR — read text from images and the screen

- **Screen** (`voxfox --ocr-select`) lets you drag a rectangle on screen; the
  text inside is OCR'd and read aloud. It uses your desktop's native region
  screenshot tool, so it works on both X11 and Wayland.
- **File** opens a document, PDF or picture and reads its text.

OCR uses Tesseract. It works with just the `tesseract-ocr` package (plus the
language data, e.g. `tesseract-ocr-nld`); `pytesseract` is optional.

## Hover mode

**Mouse** (`voxfox --hover-toggle`) reads the UI text under the mouse pointer
aloud, using the AT-SPI accessibility tree. It also works on VoxFox's own
windows.

For this to work the accessibility bus must be enabled. *Setup assistant…*
in the menu can switch it on for you (it sets the GNOME
`toolkit-accessibility` option); restart the target application afterwards.
Chromium-based browsers additionally need to be launched with
`--force-renderer-accessibility`.
Hover is most reliable on GTK and Firefox windows. It reads only the window
that is really under the pointer: minimized windows and windows covered by
another window are skipped (this uses `python3-xlib`).

## Always on top

The window stays above other windows (like the old build), via `wmctrl`. This
applies on **X11**; on Wayland the compositor controls window stacking, so it
may not take effect.

## Keyboard shortcuts

VoxFox can install up to eleven global shortcuts for you — open
**Settings → Shortcuts**, optionally change any combination by clicking it and
pressing the keys, then choose **Install shortcuts**. This works on Cinnamon,
GNOME, LXQt, XFCE and KDE Plasma; nothing is installed automatically. Seven
have a default key:

| Command                    | Action                     | Default   |
|----------------------------|----------------------------|-----------|
| `voxfox --read`            | Read selected text         | `Super+Z` |
| `voxfox --stop`            | Stop speaking              | `Super+X` |
| `voxfox --toggle-slot`     | Switch language slot       | `Super+C` |
| `voxfox --whisper-toggle`  | Dictate (speech to text)   | `Super+W` |
| `voxfox --ocr-select`      | Read a screen region (OCR) | `Super+A` |
| `voxfox --read-page`       | Read web page (experimental) | `Super+V` |
| `voxfox --touch-toggle`    | Touch button on/off        | `Super+T` |

The other four have no default key; give them one first if you want them:
OCR select & translate (`voxfox --ocr-select-translate`), Live transcription
(`voxfox --live-toggle`), Translate & read (`voxfox --translate`) and Type and
speak (`voxfox --type-speak`).

`voxfox --install-shortcuts` does the same from a terminal. Other commands
(`voxfox --pause`, `voxfox --hover-toggle`) can be bound by hand in your
desktop's keyboard settings.

Other commands: `voxfox --ocr <file>` (OCR a file, works without a running
instance), `voxfox --status`, `voxfox --quit`, `voxfox --setup`,
`voxfox --verbose`.

## Accessibility

VoxFox is built to be usable with a screen reader. All buttons have explicit
accessible names and tooltips, icon-only buttons use symbolic icons rather than
emoji, and the status line is a live region. Tested with Orca.

## Dependencies

Installed automatically:

- **Required:** `python3` (3.10 or newer), `python3-gi`,
  `gir1.2-gtk-4.0` (4.10 or newer), `gir1.2-glib-2.0`, `at-spi2-core`,
  `python3-pip`, `xdotool`, `wmctrl`, `maim`, `xclip`, `tesseract-ocr`,
  `poppler-utils`, `pulseaudio-utils`, `ffmpeg`, `libportaudio2`, `libsndfile1`
- **Recommended (pulled by default):** `python3-pyatspi`, `python3-xlib`,
  `python3-langdetect`, `python3-onnxruntime`, `tesseract-ocr-eng`, `tesseract-ocr-nld`,
  `python3-numpy`, `wl-clipboard`, `wtype`, `gnome-screenshot`, `spectacle`,
  `gir1.2-gtk-3.0`, `gir1.2-gdkpixbuf-2.0`, `python3-gi-cairo`, `grim`, `curl`,
  `zstd`, `pkexec`, `python3-speechd`

Optional, for Whisper on GPU: the NVIDIA driver, CUDA runtime and cuDNN.

## Where things live

- Program: `/usr/lib/voxfox/` (launcher `/usr/bin/voxfox`)
- Piper engine + voices: `~/.piper/`
- Whisper models cache: `~/.cache/huggingface/`
- Parakeet model: `~/.local/share/voxfox/models/`
- Settings: `~/.config/voxfox/state.json`

## For developers / source code

VoxFox is written in Python, so there is no compilation to a binary — the
program runs through the Python interpreter, and the `.deb` ships the source as
plain text in `/usr/lib/voxfox/`. Reviewing, improving and rebuilding it is
therefore straightforward.

**The source** (under `src/`) is two packages plus a launcher and assets:

- `src/voxfox_core/` — everything that is not the window: speech, dictation,
  OCR, settings. It imports no GUI toolkit, so the tests run without a display.
- `src/voxfox_ui/` — the GTK 4 interface (main window, Settings, Type and
  speak, Library, History, ...).
- `src/voxfox_gtk.py` — the small launcher that starts `voxfox_ui`.
- Assets: `locales/*.json` (translations), `icons/` (button icons and the tile
  pictograms), `dicts/` (pronunciation dictionaries), `voxfox-logo.png`,
  `LICENSE`.
- `packaging/build-deb.sh` and `packaging/build-rpm.sh` — build the packages.

`docs/STRUCTURE.md` describes every module. **Run from source** without
packaging with `python3 src/voxfox_gtk.py` (GTK 4.10 and the dependencies must
be present). **Test** with `make check` (ruff, compile, pytest).

**Build the package** (no compilation; Python byte-compiles itself at runtime):

```bash
bash packaging/build-deb.sh                 # makes src/voxfox_<version>_all.deb
VERSION=6.3.3 bash packaging/build-deb.sh   # build a specific version
```

Building needs `dpkg-deb` and `fakeroot`; `make deb` does the same.

## Supported systems

- **Operating system:** Debian-based Linux (Debian, Ubuntu, Linux Mint, Pop!_OS,
  …) for the `.deb`. On other distributions (Fedora, Arch) the source runs
  directly with `python3 src/voxfox_gtk.py`; only the prebuilt package is
  Debian-specific. Not for Windows or macOS — it relies on Linux facilities
  (AT-SPI, xdotool, the Linux Piper binary, …).
- **Desktop:** designed for GNOME. Some features are session-dependent:
  always-on-top (via `wmctrl`) works on X11, not Wayland; text selection and
  region screenshots work on both; hover (AT-SPI) works best on X11.
- **Python / GTK:** Python 3.10+ and GTK 4.10+ (since 6.1): Ubuntu 24.04,
  Linux Mint 22, Debian 13, Fedora 38 or newer. Ubuntu 22.04, Mint 21 and
  Debian 12 have an older GTK, so the package cannot be installed there.
- **CPU architecture:** the package is `Architecture: all` (pure Python). The
  practical limit is the components fetched during setup: the Piper binary is
  available for `x86_64`, `aarch64` and `armv7l`, and `faster-whisper` runs
  mainly on `x86_64` and `aarch64`.
- **GPU (optional):** an NVIDIA GPU with the CUDA runtime and cuDNN accelerates
  Whisper; otherwise everything runs on the CPU.

## Uninstall

To remove only the program:

```bash
sudo apt remove voxfox      # Fedora: sudo dnf remove voxfox
```

Your settings, the Piper voices and the keyboard shortcuts then stay. To remove
VoxFox completely, old and new versions, use the uninstall script. Run it as
yourself, not with sudo; it asks for sudo itself:

```bash
bash packaging/uninstall-voxfox.sh --dry-run   # first see what it would remove
bash packaging/uninstall-voxfox.sh
```

It removes the package (deb or rpm), files left by older versions, the
keyboard shortcuts VoxFox installed, the settings, the Piper engine and all
Piper voices VoxFox downloaded. It shows everything first and asks before it
starts. These parts it only removes when you say yes, or with an option:
Piper voices of other programs it finds, the Whisper and Parakeet models
(`--with-whisper`), the Python packages VoxFox installed for your user
(`--with-python`) and your VoxFox documents (`--with-documents`). `--all` takes
all of these, `--yes` asks nothing. Ollama, Tesseract and speech-dispatcher are
never touched.

## License

GPLv3 · © 2025 Daniël Vos · <https://voxfox.nl/manual>
