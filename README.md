<img width="1376" height="577" alt="VOXFOX-GIT-BG" src="https://github.com/user-attachments/assets/389bf7d3-8538-4748-b6ca-4e75b916f019" />

# VoxFox

A screen reader and dictation tool for Linux with a graphical (GTK4) interface,
voice selection, and speed control. Built on top of
[Piper](https://github.com/rhasspy/piper) (text-to-speech) and
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) (speech-to-text).

VoxFox is for people who want to *use* their computer with their voice and
ears — reading long articles aloud while doing the dishes, dictating an email
without touching the keyboard, or hearing a passage of code read back to spot a
mistake.

> The current release is the GTK4 build, packaged as a `.deb` and an `.rpm`.
> The older Tkinter version is no longer maintained.

## Installation

Download the package for your system from the
[Releases page](https://github.com/nozem79/voxfox/releases): every version
has a `.deb` (Debian, Ubuntu, Mint) and an `.rpm` (Fedora).

**Debian, Ubuntu, Linux Mint** (and other Debian-based distributions):

```bash
sudo apt install ./voxfox_*_all.deb
```

**Fedora** (and other RPM-based distributions):

```bash
sudo dnf install ./voxfox-*.noarch.rpm
```

**Nix / NixOS:**

```bash
nix run github:nozem79/voxfox
```

See `packaging/nix/NIXOS.md` for system-wide installation and a few
things worth checking on first use.

`apt` pulls in the runtime dependencies (`python3-gi`, `gir1.2-gtk-4.0`,
`python3-pyatspi`, `at-spi2-core`) and recommends the optional tools used by
some features (`tesseract-ocr`, `poppler-utils`, `xdotool`, `wmctrl`,
`gnome-screenshot`, `spectacle`, `wl-clipboard`, `wtype`, `python3-pip`,
audio libraries). Launch from the
application menu (under *Accessibility*) or by running `voxfox`.

The `.deb` only installs the program. The Piper engine, the default voices,
faster-whisper (dictation) and the OCR extras are downloaded **per user** on
first use — either click *Install now* on the banner the app shows when Piper
is missing, or run it headless:

```bash
voxfox --setup      # Piper engine + default voices + faster-whisper + OCR extras
```

While a model or voice downloads, a progress bar appears under the status line
so you can see how far along it is.

## First run

On first launch VoxFox notices Piper isn't installed yet and offers to set
everything up. Setup downloads:

- the Piper binary into `~/.piper/`
- two default voices: British English (`en_GB-alba-medium`) and Dutch
  (`nl_NL-pim-medium`)
- `faster-whisper` (for local dictation), via `pip --user`

The first run also creates `~/.config/voxfox/state.json` (your settings) and
logs to `~/.cache/voxfox/voxfox.log` for debugging.

For hover-to-read, the accessibility bus must be on. The menu's *Setup assistant…*
window can switch it on for you (it flips the GNOME `toolkit-accessibility`
setting); restart the target app afterwards (and
launch Chromium browsers with `--force-renderer-accessibility`).

## The window

The main window is deliberately small and hugs its content. By default the
buttons are **Read**, **Stop**, **Dictate**, **Mouse**, **Screen** and
**File**, plus the language-switch button. **Pause**, **Translate** and
**Type** are there too but start hidden. You can show or hide any button,
change their order, and scale the whole interface to 75 %, 100 % or 125 % —
all under **Settings → Appearance** (see below).

While VoxFox is reading, the **Read** button turns into **Pause** (and then
**Resume**), so a separate Pause button is rarely needed. For longer texts a
thin bar under the buttons shows how far reading has got. While dictating,
the Dictate button turns red, is called **Stop**, and its icon blinks.

The title bar has one **Menu** button (three lines) with: *Settings*, *Type
and speak*, *Library*, *History*, *Live transcription*, *Setup assistant…*,
*About VoxFox* and *Quit* (Ctrl+Q). Hover the mouse over a button to see in one
sentence what it does and which shortcut belongs to it.

A status line appears below the buttons while something is happening and hides
itself when idle. It is exposed as a live region, so a screen reader announces
messages like "Reading…" automatically. Just below it, a progress bar shows the
progress of any download in flight.

| Button    | Function                                                 |
|-----------|----------------------------------------------------------|
| Read      | Read the selected text aloud; while reading: Pause / Resume |
| Stop      | Stop speaking immediately                                |
| Pause     | Pause / resume (hidden by default)                       |
| Dictate   | Record your voice; Whisper transcribes it and types it   |
| Mouse     | Toggle hover-to-read (also works on VoxFox's own windows) |
| Screen    | Draw a box around part of the screen and read its text (OCR) |
| File      | Open a document, PDF or picture and read it aloud        |
| Translate | Translate the selection and read it (hidden by default)  |
| Type      | Open Type and speak (hidden by default; also in the menu) |
| Language  | Switch between Language 1 and Language 2                 |

Settings is a list of sections on the left: *Languages*,
*Pronunciation*, *Dictation*, *Translation and AI*, *Shortcuts*,
*Appearance*, *Touch button* and *General*. Changes are saved straight away.

## Reading text aloud

Select text in any application, then press **Read** (or your shortcut). The
selected text is read in the active slot's voice. Long passages are split into
chunks and read one after another, so you can **Pause** and **Stop** along the
way.

When the text comes from OCR or a selection that is only word-wrapped (for
example copied from a PDF), VoxFox joins those wrapped lines into proper
paragraphs first, so it doesn't pause in the middle of a sentence. You can turn
that off under *Settings → General* (see below).

## Two language slots

VoxFox keeps two independent voice slots — *Language 1* and *Language 2* — each
with its own language, voice and speed. The language-switch button flips
between them in one click, which is much faster than reopening a picker when you
regularly read in two languages. The interface language follows Slot 1. When
you change a slot's language, VoxFox picks the best voice for it by itself.
Both slots are set under Settings, Languages, each on its own tab.

Each slot has a **speech engine**:

- **Piper** (built in, the default) — fast, natural offline voices that VoxFox
  downloads for you.
- **Speech-dispatcher** — use the voices of other programs on your computer,
  such as espeak-ng, RHVoice or the commercial Voxin. Choose a *module* and
  then a *voice*. This choice only appears when speech-dispatcher is installed
  (with its Python part, `python3-speechd`). If a program such as Pied has
  hidden modules, VoxFox says so and offers **Make available**.

Every slot also has a **preview**: type a sentence (it starts as "This is a
sample voice. Does this sound good?" in the slot's language) and press
**Play** to hear the voice with the current speed and pitch.

### Detect language automatically

Turn on **Detect language automatically** under Settings, Languages, and VoxFox
reads each text with the slot whose language it is in. Only the two slot languages are
candidates: with English in slot 1 and Dutch in slot 2, an English text uses
slot 1 and a Dutch text slot 2. A text in a third language, a very short text
or an unclear case uses the slot that is active. Hover reading and typing aloud
are not affected. This needs the small package `python3-langdetect`. The deb and rpm
recommend it, so it is normally installed already; if not, VoxFox installs it
when you turn the option on.

## Pronunciation dictionary

VoxFox can re-spell words before they are spoken — handy for names,
abbreviations and loanwords the voice gets wrong. Two layers work together:

![How the two pronunciation layers combine](docs/img/pronunciation-layers.svg)

- **Built-in** — a community dictionary (`dicts/*.json`) that ships with
  VoxFox and is always active. It never appears in Settings, so it can keep
  growing without cluttering your list.
- **Yours** — open *Settings → Pronunciation* to edit the dictionary for
  slot 1's language. Add rules as *word → pronounce as* (e.g.
  `VoxFox → Voks-foks`, `GUI → goo-ee`), and use the ▶ button on each rule
  to hear that single word. A rule you add always overrides the built-in
  one for that word.

Matching is whole-word and case-insensitive, and the rules apply to
everything spoken in that language (Read, Hover, OCR). Your rules are
stored per language in your settings file.

## History

VoxFox keeps your last 20 read and dictated items. Open *Menu → History* to see
them: each entry can be read again (▶) or copied to the clipboard so you can
paste it wherever you like. **Clear all** empties the list. Stored in
`~/.config/voxfox/history.json`.

(Copy rather than re-type: VoxFox stays always-on-top and holds focus, so typed
text would land in the wrong window — copying lets you paste it where you
actually want it.)

## Type and speak

*Menu → Type and speak* (or the **Type** button, once switched on) opens a
window where you type a text and VoxFox says it out loud: for people who
cannot speak, or not right now, and to hear how a text sounds.

- Type and press **Enter** to say it; **Shift+Enter** starts a new line,
  **Escape** stops. Select part of the text to say only that part.
- After speaking the text stays selected: typing starts a new text, Enter
  says the same one again. Or tick *Empty the text box after speaking*.
- *Say each word while typing* says every word as soon as it is finished.
- *Said earlier* lists the last 10 sentences; click one to say it again, or
  the pencil to put it back in the box. The sentences also appear in
  History; **Clear list** removes them from both.
- **A− / A+** (or Ctrl+plus / Ctrl+minus) change the text size; the language
  button switches between Language 1 and 2.
- **Full screen** (top right, or F11). While the window is full screen or
  maximised, the small main VoxFox window is minimised so it does not sit on
  top; it comes back afterwards.
- Also `voxfox --type-speak`, and a shortcut you can set under
  *Settings → Shortcuts* (none by default).

### Tiles

Switch on **Tiles** and the text box shrinks to about two lines; the rest of
the window becomes a board of tiles. Pressing *Ik*, *heb* and *dorst* builds
"Ik heb dorst"; **Speak** (or Enter) says the sentence. Each tile is said
when pressed (*Say a tile when it is pressed*), **Remove word** takes the
last word off, and after speaking the next tile starts a new sentence.

- Ready-made boards for Dutch, English, German, French and Spanish (other
  languages get the English one), with example sentences at the top.
- Every ready-made tile has a pictogram on the left of its text (50 SVG
  pictures in `icons/tiles/`, shared by all five boards). A board you
  changed in 6.1 gets them once, on the tiles that still have their
  ready-made text and no picture of their own.
- Colours per kind of word, as on many communication boards: people yellow,
  actions green, describing words blue, things and feelings orange, social
  words pink, questions purple, sentences grey.
- **Change tiles**: click a tile to change its text or kind, move it earlier
  or later, or remove it (after asking); drag a tile onto another one to
  move it there; **New tile** adds one; **Standard tiles** puts the
  ready-made board back (after asking). Each language has its own board.

### Pictures on tiles

In the tile dialog, **Choose picture…** adds an icon or photo (PNG, JPEG,
SVG, WebP or GIF). **Place** puts it on the left (default), right, or in the
middle above the text; the text gets a little smaller so both fit.

- Pictures are at most 50 kB; a bigger one is scaled down automatically
  (icons stay PNG where possible, photos become JPEG).
- The first time, VoxFox asks where the folder for tile pictures should go
  (standard: inside the VoxFox documents folder) and makes it. Change it
  later under *Settings → General*; the pictures are copied along.
- The picture chooser opens in the folder the previous picture came from.

## Settings → General

The *General* section holds:

- **Merge wrapped lines into paragraphs** (on by default) — the line-joining
  behaviour described under *Reading text aloud*. Turn it off to read every
  line on its own, which is what you want for lists, code or addresses.
- **Import / Export settings** — save the current configuration to a JSON file
  and restore it on another machine. Voices referenced in an imported file are
  downloaded automatically on first use.
- **Documents** — the folder of the document library, and the **folder for
  tile pictures** of Type and speak, each with **Change…**.

```bash
# On the source machine: Settings → General → Export to voxfox-settings.json
scp voxfox-settings.json other-machine:~/
# On the other machine: open VoxFox, Settings → General → Import
```

## Settings → Appearance

The *Appearance* section lets you tailor the toolbar and overall look:

- **Interface size** — scale the whole window to 75 %, 100 % or 125 %. Useful
  on high-DPI screens or when you want larger hit targets.
- **Light or dark** — *Like the system* (default), *Light* or *Dark*. VoxFox
  uses the light or dark variant of your desktop theme where there is one.
- **Button display** — show the toolbar buttons as *icon only*, *icon and
  text*, or *text only*. With icon-only buttons the text stays available as a
  tooltip, and screen readers keep announcing the button names in every mode.
- **Orientation** — lay the buttons out *horizontally* (rows, the default) or
  *vertically* (a narrow column you can park at the edge of your screen).
  Vertical with icon-only gives the narrowest form: the title bar shrinks to
  just a close button and the menu button moves to the bottom of the column.
- **Window** — *Keep above other windows*.
- **Buttons** — show or hide each toolbar button with a checkbox, and reorder
  them with the up/down arrows. *Pause*, *Translate* and *Type* start hidden;
  switch them on here. The layout is remembered.

The *Shortcuts* section is covered under **Keyboard shortcuts** below.

## Speech-to-text (Whisper)

Click **Dictate** to start recording, click again to stop. The transcribed text
is then typed where your cursor is. Long dictations (over ~200 characters) are
pasted via the clipboard rather than typed, so they appear instantly.

Settings live on the *Dictation* tab:

- **Model** — bigger = more accurate but slower and more memory:
  - `tiny` — fastest, weak accuracy
  - `base` — fast, ok for English
  - `small` — recommended default; good multilingual
  - `medium` — better, ~1.5 GB
  - `large-v3` — best, ~3 GB and slow on CPU
  - `parakeet-v3` — NVIDIA Parakeet (since 6.3): almost as accurate as
    `large-v3` and fast on a normal processor, no graphics card needed.
    25 European languages (Dutch, English, German, French, Spanish and
    more); for other languages VoxFox uses Whisper `small`. About 670 MB.
    The **Install speech recognition** button installs `onnx-asr` for it.
- **Speech recognition** — only shown when Myna is installed: *VoxFox (own
  model)* or *Myna* (see below)
- **Compute** — *Auto* uses an NVIDIA GPU when detected (CUDA + cuDNN),
  otherwise the CPU, and falls back to CPU if GPU init fails
- **Mic** — choose a specific input device, or leave at *Default*
- **Confirm transcription before typing** — show a preview popup with the transcription so you can review and edit it, then copy it to the clipboard and paste it yourself with Ctrl+V (rather than having VoxFox type it)
- **Max. recording length** — recording stops automatically after this many seconds (default 120), even if Speak/Stop is never pressed again; a safety net if dictation is left running by accident. Enforced both by VoxFox and, a few seconds later, by the OS itself, so a forgotten recording can't run away even if VoxFox stops responding
- **Backend** — *Local* (runs faster-whisper here) or *Remote API* (see below)

The active slot's language is used as a hint for Whisper, which is far more
reliable than auto-detect. Models are downloaded on first use and cached under
`~/.cache/huggingface/`; use the **download** button next to the model dropdown
to fetch one ahead of time (with a progress bar). The Parakeet model is kept
in `~/.local/share/voxfox/models/` instead, so it is easy to find and remove.

### Myna (Ubuntu's own dictation)

Ubuntu 26.10 ships [Myna](https://github.com/canonical/myna), an offline
dictation tool. When Myna is running, the *Dictation* tab offers a choice
under **Speech recognition**. With *Myna*, the Dictate button (and
`Super+W`) starts and stops Myna: Myna records, recognises and types the
text itself, and the button turns red while it listens. Choose Myna's
language and model in Myna Settings. Because VoxFox never sees the text,
these dictations are not in History. If Myna is not running, Dictate uses
VoxFox's own model and says so. Live transcription always uses VoxFox's
own model.

### GPU notes

*Auto* compute speeds up the larger models when a CUDA runtime and cuDNN are
present. On older NVIDIA cards (Pascal, e.g. a Tesla P40) VoxFox uses the
`int8` compute type rather than `float16`, which would crash or run slowly, and
cascades through compute types before falling back to the CPU. Piper TTS uses
the bundled CPU build — it is already faster than real time, so no GPU build is
shipped for it.

### Remote Whisper API

If you have a server with a GPU, route transcription to it instead of running
Whisper on the laptop. VoxFox speaks the OpenAI Audio API
(`POST /v1/audio/transcriptions`), which most self-hosted Whisper servers
implement:

- [faster-whisper-server / Speaches](https://github.com/speaches-ai/speaches)
- [whisper.cpp server](https://github.com/ggerganov/whisper.cpp/tree/master/examples/server)
- [LocalAI](https://localai.io/) with the Whisper backend
- OpenAI's hosted Whisper API itself

Set **Backend** to *Remote API* and fill in:

- **URL** — the base URL, e.g. `http://gpu-box:8000/v1`. Trailing slashes don't
  matter; VoxFox appends `/audio/transcriptions`.
- **Model** — the name your server expects (e.g.
  `Systran/faster-whisper-large-v3`, or `whisper-1` / `gpt-4o-transcribe` for
  OpenAI).
- **API key** — optional; blank for most self-hosted servers.

Click **Test** to verify the connection without recording. If the remote server
is unreachable or errors during dictation, VoxFox falls back to the local model
so you don't lose the recording, and the status bar tells you it happened.

#### Example: OpenAI

| Field   | Value                              |
|---------|------------------------------------|
| URL     | `https://api.openai.com/v1`        |
| Model   | `whisper-1` or `gpt-4o-transcribe` |
| API key | `sk-...` (your OpenAI API key)     |

#### Example: faster-whisper-server (self-hosted on a GPU box)

```bash
docker run --gpus all -p 8000:8000 fedirz/faster-whisper-server:latest-cuda
```

| Field   | Value                             |
|---------|-----------------------------------|
| URL     | `http://gpu-box.local:8000/v1`    |
| Model   | `Systran/faster-whisper-large-v3` |
| API key | (leave blank)                     |

## Live transcription

VoxFox can show what's being said around you as large, continuously updating
text — useful as personal captions for anyone who follows written language
more easily than spoken language, including some forms of aphasia or hearing
loss. Turn it on from the **VoxFox menu → Live transcription**; a separate
window opens and starts listening straight away.

The window is freely resizable and independent of the main VoxFox window, so
you can park it wherever suits you. It has its own controls:

- **A− / A+** in the title bar change the text size (14–56 px), remembered
  between sessions.
- **Sensitivity** (High / Medium / Low) controls how easily speech is
  detected — High suits quiet laptop microphones, Low suits noisy places
  with a good microphone.
- A pause of about 2.5 seconds or more starts a new paragraph, so the
  transcript reads like natural conversation rather than one long line.
- **Clear** empties the window; **Copy** puts everything currently shown on
  the clipboard.

Nothing here is saved: the text is not added to History, and closing the
window discards it. Use Copy first if you want to keep something.

A keyboard shortcut can be set for it in **Settings → Shortcuts** (see
below) — unlike the other actions it has no default key, so assign one
yourself before installing.

## Translate & read

Select text in any language, trigger **Translate**, and VoxFox translates it
into the language of Language 1 and reads it aloud with that voice. The
feature is off by default: enable the Translate button under **Settings →
Appearance**, and assign a keyboard shortcut of your choice under **Settings →
Shortcuts** (like live transcription, it ships without a default binding).

Translation runs through any OpenAI-compatible API, configured under
**Settings → Translation and AI** with a URL, a model name and an optional API key:

- **Local (private):** an [Ollama](https://ollama.com) server on your own
  machine — the default, `http://localhost:11434/v1` with e.g. `llama3.2`.
  Nothing leaves your computer.
- **Remote:** OpenAI (`https://api.openai.com/v1` plus your API key) or any
  other provider that speaks the same protocol.

The **Test connection** button checks the endpoint and whether the chosen
model is available. Long selections are translated paragraph by paragraph
with progress shown in the status bar; translations are saved to History.

If no Ollama is installed yet, an **Install Ollama** button appears under the
connection test (only when the URL points at this computer). It asks for your
administrator password, downloads Ollama and registers it as a background
service; afterwards pick a model under *Suggested lightweight translation
models* and press **Pull**. It deliberately does the base install only and
never touches graphics drivers: Ollama's own `install.sh` can add NVIDIA's
repository and install its driver stack when it finds an NVIDIA card, so
VoxFox does not run it (for GPU acceleration, run that script yourself
afterwards). It needs `curl`, `zstd` and `pkexec` (PolicyKit). On NixOS the
button is replaced by a pointer to `services.ollama.enable = true;`.

## OCR — read PDFs, images, and screen regions

VoxFox can extract text from documents and images and read it aloud:

- **OCR** opens a file picker. Select a PDF or image (PNG, JPG, BMP, TIFF,
  WEBP). PDFs with a real text layer extract instantly via `pdftotext`; scanned
  PDFs and plain images go through Tesseract OCR automatically.
- **Select** takes a screenshot, shows it full-screen, and lets you drag a
  rectangle around the text you want (Escape cancels). The region is OCR'd and
  read aloud in the active voice.

A shortcut-only variant, **OCR select & translate**, adds a translation
step: it OCRs the region, translates the result into the language of
Language 1, and reads that aloud — for a screenshot, image, or video
still in another language. Like live transcription, it has no toolbar
button (Select already has one, and this is a variant of it rather than
a separate everyday action); assign a key for it under **Settings →
Shortcuts**.

OCR output has its word-wrapped lines merged into paragraphs (the *General*
toggle), so reading flows naturally instead of pausing at every line.

The OCR language follows the active slot. If Slot 1 is Dutch, Tesseract uses
`nld+eng`. Install the matching language pack (`tesseract-ocr-nld`,
`tesseract-ocr-deu`, …).

### From the command line

```bash
voxfox --ocr /path/to/document.pdf
voxfox --ocr /path/to/screenshot.png
```

If VoxFox is running, the text is sent to it and read aloud. If not, it's
printed to stdout — handy for scripts.

### OCR dependencies

`apt` recommends these with the package; to install manually:

```bash
sudo apt install tesseract-ocr tesseract-ocr-nld tesseract-ocr-deu \
                 tesseract-ocr-fra tesseract-ocr-spa tesseract-ocr-ita \
                 tesseract-ocr-por poppler-utils gnome-screenshot
```

A screenshot tool is needed for **OCR-select**. VoxFox uses `maim`/`scrot`
on X11; on Wayland, `quickshot` (bundled, installed alongside `voxfox`) is
tried first, then `spectacle` directly, then the system screenshot portal
(built into GTK), then `gnome-screenshot`. Add more `tesseract-ocr-<lang>`
packages for extra languages.

## Hover mode

When hover mode is on, the text under your mouse pointer is read automatically —
no need to select first. Useful for skimming lists, menus, or
accessibility-poor websites. It works best on X11 and XWayland; on pure Wayland
it depends on AT-SPI events, which not every app emits, so some windows do
nothing. Toggle with **Mouse**, `--hover-toggle`, or your shortcut.

Only the window that is really under the pointer is read: minimized windows
and windows covered by another window are skipped (this uses `python3-xlib`).
Chrome, Chromium and other Chromium-based browsers only share their page
text when started with `--force-renderer-accessibility`, or when
accessibility is switched on in `chrome://accessibility`.

Hover reading also works on VoxFox's own windows — the buttons, the menu,
every section of Settings and the tiles of Type and speak — and keyboard focus
moving inside them is read too.

## Always on top

The window floats above other windows. This is done via `wmctrl` and only
applies on X11; under a Wayland session the compositor controls stacking and it
may not apply. VoxFox re-asserts the "above" state shortly after launch and
again whenever it loses focus, so opening another application doesn't push it
behind.

## Touch button

For touchscreens (and anyone who prefers one big button to shortcuts),
Settings → Touch button shows a round orange button that floats above all
windows. Drag it anywhere; VoxFox remembers where. What it does:

| Gesture         | Standard action                         |
|-----------------|-----------------------------------------|
| Tap once        | Choose a screen area and read it (OCR)  |
| Tap twice       | Pause / resume                          |
| Tap three times | Read web page                           |
| Tap four times  | Show or hide the VoxFox window          |
| Tap five times  | Switch the touch button off             |
| Press and hold  | Stop, and clear the selection           |

Each gesture can be set to any VoxFox action, or to nothing. Switching the
button off (five taps) brings back the VoxFox window with its ordinary
buttons; switch it on again in Settings or with `Super+T`
(`voxfox --touch-toggle`), which also switches it off. A single tap
acts after about a third of a second, because VoxFox first waits to see
whether a second tap follows. "Clear the selection" empties the highlighted
text (primary selection) so it is not read again; the ordinary clipboard is
left alone. Tapping the button does not take the keyboard focus from the
program you are reading in.

The button shows what it is doing: it lights up once for each tap it
understood (twice for a double tap, and one longer flash for a hold), pulses
softly while VoxFox reads aloud, and stays light while reading is paused. If
animations are switched off in your desktop settings, GTK leaves out the
fading.

The button steps aside while a window is full screen on its monitor (a
video, a game, a presentation) and comes back when that window leaves full
screen. Tick *Hide the VoxFox window while the touch button is on* to keep
only the button on screen; the window goes away when you close Settings.
Start VoxFox again from the app menu to see the window, or give a gesture the
action *Show or hide the VoxFox window*.

Like *Always on top*, this needs an X server: X11, or Wayland with VoxFox
running through XWayland (VoxFox does that itself when the button is on;
restart VoxFox after switching it on). On Wayland without XWayland the button
is an ordinary small window that other windows can cover.

## Command-line interface

VoxFox runs as a single instance with a local Unix socket. When the GUI is
running, these flags forward to it so a shortcut press is instant:

```
voxfox                    # Start the GUI (or focus the existing one)
voxfox --read             # Read the currently selected text
voxfox --pause            # Pause / resume current speech
voxfox --stop             # Stop speaking
voxfox --toggle-slot      # Switch between Language 1 and Language 2
voxfox --hover-toggle     # Toggle hover mode on/off
voxfox --whisper-toggle   # Start/stop dictation (speech-to-text)
voxfox --live-toggle      # Open/close the live transcription window
voxfox --type-speak       # Open the Type and speak window
voxfox --translate        # Translate the selection and read it
voxfox --read-page        # Read the focused web page (experimental)
voxfox --ocr-select       # Select a screen region and read its text (OCR)
voxfox --ocr <file>       # OCR a PDF or image and read aloud (works without GUI)
voxfox --status           # Print whether VoxFox is running
voxfox --quit             # Ask the running instance to quit
voxfox --setup            # Download Piper + voices + Whisper, then exit
voxfox --verbose          # Enable debug logging
```

## Keyboard shortcuts

VoxFox can register ten global shortcuts for you, but never does so
automatically — some desktops already use these keys for other things. Six
of them ship with a suggested default; the other four (OCR select &
translate, Live transcription, Translate & read, Type and speak) have no
default, so give them a key of your own before installing if you want them. Open
**Settings → Shortcuts**, optionally change any combination (click it and press
the keys you want), then choose **Install shortcuts**. They are written to your
desktop on **Cinnamon, GNOME, LXQt, XFCE and KDE Plasma** (on Cinnamon the desktop is
briefly reloaded so the new keys take effect immediately). **Reset to defaults**
restores the originals, and you can always change or remove them later in your
desktop's own keyboard settings.

The eleven installable actions and their defaults:

| Action          | Command                   | Default   |
|-----------------|---------------------------|-----------|
| Read            | `voxfox --read`           | `Super+Z` |
| Stop            | `voxfox --stop`           | `Super+X` |
| Switch language | `voxfox --toggle-slot`    | `Super+C` |
| Dictate         | `voxfox --whisper-toggle` | `Super+W` |
| OCR select      | `voxfox --ocr-select`     | `Super+A` |
| Read web page   | `voxfox --read-page`      | `Super+V` |
| Touch button on/off | `voxfox --touch-toggle` | `Super+T` |
| OCR select & translate | `voxfox --ocr-select-translate` | *(none)* |
| Live transcription | `voxfox --live-toggle` | *(none)*  |
| Translate & read | `voxfox --translate`    | *(none)*  |
| Type and speak  | `voxfox --type-speak`     | *(none)*  |

You can also run `voxfox --install-shortcuts` from a terminal. Other commands
(`voxfox --pause`, `voxfox --hover-toggle`) aren't in the installer but can be
bound by hand in your desktop's keyboard settings — every press calls the
running instance via the CLI flags above.

## Reading a web page (experimental)

Select the page's address — `Ctrl+L` in the browser highlights the address
bar — and press `Super+V` (or run `voxfox --read-page`). VoxFox fetches the
page itself and reads the article aloud; the page title appears in the status
line so it is always clear which page is being read. Any selected text
containing a URL works, so a link in an e-mail or document is fine too.

Extraction happens in two stages:

1. The main content is extracted structurally: menus, banners, sidebars,
   footers and scripts are skipped, and a `<main>`/`<article>` section wins
   when the page marks one up. No AI involved, nothing is ever invented.
2. Optionally an **AI (Ollama)** refines what is left, configured under
   **Settings → Web page**: *Filter only* keeps the original sentences and
   strips leftover adverts and snippets of other articles; *Summarize* reads
   a spoken-friendly summary instead.

Stage 2 needs a running [Ollama](https://ollama.com) with a downloaded model
(for example `ollama pull llama3.2`). The URL, an optional **API key** (sent
as a Bearer token, for Ollama behind a reverse proxy on another machine) and
the model name are configurable; *Test connection* lists the models it finds.
If Ollama is unreachable, VoxFox falls back to the stage-1 text.

Notes: the fetch sees the page as an anonymous visitor, so content behind a
login can differ from what the browser shows. Pages that only render with
JavaScript are retried automatically in a headless (invisible) Chromium when
one is installed — Chromium, Chrome, Brave and Edge are detected.
Without a selected URL, VoxFox falls back to reading the focused tab over
AT-SPI (needs the accessibility bus; Chromium needs
`--force-renderer-accessibility`).

## Adjusting speed

Each language slot has its own speed slider (0.5x–2.0x), so you can keep Slot 1
at 1.0x for careful reading and Slot 2 faster for skimming. 1.3x is comfortable
speed-listening for most people once you're used to the voice.

## Interface language

The interface follows **Slot 1's language**: set it to German and the buttons,
tooltips, menus and status messages switch to German; set it to French and
everything switches to French. 23 interface languages ship out of the box —
run VoxFox and open the language dropdown for the full, current list, or see
`locales/` in the source repository. Choosing Arabic or Persian also flips the
whole interface to right-to-left. Every listed language has a matching Piper
speech voice and works for dictation too; for OCR, install the matching
Tesseract language pack (e.g. `tesseract-ocr-chi-sim`, `tesseract-ocr-ara`,
`tesseract-ocr-fas`) for languages beyond English and Dutch, which are
installed by default.

Bundled translation files live in `/usr/share/voxfox/locales/` once
installed. To improve a translation or add a language: in the source
repository, copy `locales/en.json` to `locales/<code>.json`, set `_meta.name`
to the native language name, translate the right-hand side of each
entry (leave the English keys on the left alone), and restart VoxFox. Missing
entries fall back to English, so partial translations work fine.

## Accessibility

Buttons carry accessible names and tooltips, the status line is a live region,
and labels avoid emoji (which some screen readers read out character by
character). Hover-to-read and switching on the accessibility bus (via the
*Setup assistant…*) are described above.

## Dependencies

Installed by the package:

- `python3-gi`, `gir1.2-gtk-4.0` (4.10 or newer) — the GTK4 interface
- `python3-pyatspi`, `at-spi2-core` — hover-to-read

Recommended (enable specific features): `tesseract-ocr` + language packs and
`poppler-utils` (OCR), `xdotool` (typing dictation on X11), `wmctrl`
(always-on-top), `gnome-screenshot`/`spectacle` (region select),
`wl-clipboard`/`wtype` (clipboard and typing on Wayland), `python3-pip`
(installing faster-whisper), `python3-xlib` (hover reads the right window),
`python3-langdetect` (detect language automatically), `python3-onnxruntime`
(Piper voices with far less CPU), and audio libraries.

Downloaded per user on first use: the Piper engine and voices, and
`faster-whisper` for local dictation.

## Where things live

| Path                                | Contents                                        |
|--------------------------------------|--------------------------------------------------|
| `~/.local/share/voxfox/voices/`     | Your own downloaded voices                      |
| `~/.local/share/voxfox/.migrated`   | One-time migration marker (see below)           |
| `~/.config/voxfox/state.json`       | Your settings                                   |
| `~/.config/voxfox/history.json`     | Read/dictation history                          |
| `~/Documents/VoxFox/`               | Document library (change under Settings → General) |
| `~/Documents/VoxFox/Tile pictures/` | Pictures on tiles (the folder you chose)        |
| `~/.cache/voxfox/voxfox.log`        | Log file                                        |
| `~/.cache/huggingface/`             | Cached Whisper models (respects `$HF_HOME`)     |
| `~/.local/share/voxfox/models/`     | The Parakeet model, once downloaded             |
| `~/.piper/`                         | Piper engine, and any not-yet-migrated voices   |
| `/usr/share/voxfox/voices/`         | System-wide voices (e.g. bundled by FoxOS), read-only |
| `/usr/share/voxfox/locales/`        | Bundled translations                            |
| `/usr/share/voxfox/dicts/`          | Bundled pronunciation dictionaries              |
| `/usr/lib/voxfox/`                  | Program code                                    |

A voice is looked up in that order top to bottom, first match wins, so a
personal copy always overrides a system one of the same name; only the
first row is ever written to. Voices found in a legacy location
(`~/.config/voxfox/voices` or `~/.piper`) are moved into
`~/.local/share/voxfox/voices` once, automatically, the first time you
start VoxFox after upgrading from an older version.

## Supported systems

VoxFox needs GTK 4.10 or newer (since 6.1): Ubuntu 24.04, Linux Mint 22,
Debian 13, Fedora 38 or newer. Older releases (Ubuntu 22.04, Mint 21,
Debian 12) have an older GTK; VoxFox then says so and does not start.

Debian, Ubuntu, Linux Mint and derivatives with GTK4 (via the `.deb`), and
Fedora (via the `.rpm`, tested on Fedora Workstation; other RPM-based
distributions such as openSUSE may need different dependency names and are
untested). X11 gives the full
feature set (hover, always-on-top, region select via `xdotool`/screenshot
tools). Wayland works for the core reading and dictation, but always-on-top and
parts of hover depend on the compositor and may be limited.

## For developers

The code is split into a UI-agnostic backend (the `voxfox_core/` package:
speech, dictation, OCR, settings) and a GTK4 front-end (the `voxfox_ui/`
package, with the main window and the Settings window as sub-packages),
with `voxfox_gtk.py` as a thin launcher. `docs/STRUCTURE.md` describes
every module and how they fit together. Translations are
plain JSON files under `locales/`, key-aligned across all languages. See
`CHANGELOG.md` for the version history.

### Tests

`voxfox_core` has no GTK/AT-SPI/network dependency at import time, so its
pure functions (text chunking, document reading, pronunciation replacement,
settings migration...) have a real pytest suite under `tests/`:

    pip install pytest ruff
    ruff check src/ tests/
    python3 -m pytest tests/ -v

Both run in a `.github/workflows/ci.yml` GitHub Action on every push and
pull request. `voxfox_ui` (the GTK layer) isn't covered here — it needs a
live display for anything beyond a bare import, which is better exercised
by hand against a real desktop than faked in CI.

Packaging and release helpers live in `packaging/`:

- `VERSION=x.y bash packaging/build-deb.sh` builds the Debian package, and
  `VERSION=x.y bash packaging/build-rpm.sh` the RPM (Fedora). Both mirror the
  same file layout and bundle `locales/` and, when present, `dicts/`.
- The Piper engine download is pinned to `PIPER_VERSION` in
  `src/voxfox_ui/common.py`
  and verified against the SHA-256 sums in `PIPER_SHA256` before extraction.
  When bumping `PIPER_VERSION`, regenerate those sums by running
  `python3 packaging/pin_piper_hashes.py` on a machine with internet access
  and pasting its output over the `PIPER_SHA256` block.
- `packaging/merge_dict.py` merges community pronunciation submissions (a CSV
  of `taal;woord;uitspraak`) into the bundled dictionaries in `dicts/`.
- `packaging/uninstall-voxfox.sh` removes VoxFox completely, old and new
  versions, for testing a genuinely clean install; see Uninstall below.
- Icons live in `icons/hicolor/scalable/actions/` as `voxfox-<id>-symbolic.svg`,
  loaded via `Gtk.Image.new_from_icon_name` at a fixed pixel size set in code.
  Only `viewBox="0 0 24 24"` on the root `<svg>` element, no `width`/`height`
  attributes: those define a separate "natural size" that conflicts with the
  requested render size on some GTK/librsvg combinations, which is what
  caused every icon to render as only its top-left portion on Fedora KDE.
- `src/quickshot.py` is a separate, standalone tool (GTK3, since it can't
  share a process with VoxFox's own GTK4) that OCR-select tries before
  anything else on Wayland. It does its own non-interactive full-screen
  capture, then handles region selection itself in a plain window rather
  than asking the desktop's portal backend for an interactive one — see
  `_grab_region_to_file()`'s docstring in `voxfox_ui/screenshot.py` for why
  that matters on KDE specifically. Built and packaged as `/usr/bin/voxfox-quickshot`
  alongside `voxfox`; it can also be run standalone (`voxfox-quickshot --help`).

## Troubleshooting

**"No speech detected" after dictating** — mic muted at the OS level, the wrong
input device selected in the Dictation tab, speaking too softly (Whisper drops
near-silence), or a clip under ~0.3 s.

**Read does nothing / "Nothing selected"** — VoxFox reads the X11 *primary*
selection on X11/XWayland and the *clipboard* on pure Wayland. On Wayland with
an app that doesn't sync the clipboard, copy explicitly (`Ctrl+C`) first.

**Hover doesn't trigger in some apps** — hover relies on AT-SPI events; some
apps (notably Electron ones) emit them sparsely or not at all. Use Read on a
selection instead.

**OCR-select does nothing** — no screenshot tool is installed or working.
VoxFox uses `maim`/`scrot` on X11; on Wayland it tries `quickshot` first
(bundled, installed alongside `voxfox` — needs `gir1.2-gtk-3.0`,
`gir1.2-gdkpixbuf-2.0` and `python3-gi-cairo`), then `spectacle` directly,
then the system screenshot portal (built into GTK, no extra package
needed), then `gnome-screenshot` or `flameshot` — install one of those if
none of the above work on your desktop. `grim`+`slurp` also works, but
only on wlroots-based compositors such as Sway — GNOME's Mutter and KDE's
KWin don't support the protocol it needs.

**Dictation was left running** — recording stops on its own after the configured maximum length (Settings → Dictation → Max. recording length), enforced independently of VoxFox's own process so a forgotten recording can't grow unbounded. Lower the limit there for an even tighter safety margin.

**A KDE shortcut doesn't fire** — KDE silently drops a global shortcut if
the key is already used by another application or by Plasma itself.
Settings → Shortcuts now detects this when you install and lists which
key(s) collided and with what; free the key in KDE's own System Settings
→ Shortcuts, or pick a different one for VoxFox.

**Remote Whisper times out** — the remote backend has a 60-second per-request
timeout. Use a faster model on the server, or make shorter recordings.

**OCR returns gibberish** — the Tesseract language pack for the active slot
isn't installed. Check `tesseract --list-langs`; install e.g.
`sudo apt install tesseract-ocr-nld`.

**Reading pauses oddly / merges things it shouldn't** — toggle *Settings → General
→ Merge wrapped lines into paragraphs* off (or on) to match the text you're
reading.

**Everything else** — VoxFox logs to `~/.cache/voxfox.log`; start with
`voxfox --verbose` for debug-level messages.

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

VoxFox is free software under the GNU General Public License v3 (or later).
Copyright (C) 2025 Daniël Vos. See `LICENSE` for the full text.
