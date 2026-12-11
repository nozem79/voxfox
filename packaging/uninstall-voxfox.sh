#!/usr/bin/env bash
# VoxFox uninstaller: removes VoxFox completely, old and new versions.
#
# Copyright (C) 2025 - Daniël Vos
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License, version 3 or later.
#
# What it removes (always):
#   - the package: deb (apt, also a half-removed "rc" one) or rpm (dnf/zypper)
#   - what an old or hand-made install left behind: /usr/lib/voxfox,
#     /usr/share/voxfox, /usr/bin/voxfox, /usr/local/bin/voxfox, /opt/voxfox,
#     ~/.local/bin/voxfox, menu entries, icons, the polkit rule
#   - the keyboard shortcuts VoxFox installed (GNOME, Cinnamon, KDE, XFCE,
#     LXQt), only the ones whose command starts with "voxfox"
#   - settings, history, log and cache (~/.config/voxfox, ~/.cache/voxfox,
#     and the loose files from before 5.0)
#   - all Piper voices and the Piper engine VoxFox downloaded (~/.piper,
#     ~/.local/share/voxfox/voices) and the Parakeet model
#
# What it only removes when you say so:
#   - Piper voices of OTHER programs that it finds (asked separately)
#   - --with-whisper   VoxFox's Whisper and Parakeet models in the Hugging Face
#                      cache (other Hugging Face models are left alone)
#   - --with-python    the Python packages VoxFox installed with pip for your
#                      user (faster-whisper, onnx-asr, langdetect, ...); only
#                      from your own user folder, never system packages
#   - --with-documents the VoxFox document library (your scanned documents)
#
# Never touched: Ollama and its models, Tesseract, speech-dispatcher, and
# Python packages installed by your package manager.
#
# Other options:
#   --all        all of the --with-... options above
#   --dry-run    only show what would be removed
#   --yes        do not ask (without --all, the optional parts stay)
#
# Run it as yourself, not with sudo: it asks for sudo only for the system
# parts. Safe to run again.

main() {
set -u

# ── language ──────────────────────────────────────────────────────────────────
case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in
    nl*) NL=1 ;;
    *)   NL=0 ;;
esac
t() { if [ "$NL" = 1 ]; then printf '%s' "$1"; else printf '%s' "$2"; fi; }
say() { printf '%s\n' "$(t "$1" "$2")"; }

# ── options ───────────────────────────────────────────────────────────────────
DRY=0; YES=0; W_WHISPER=0; W_PYTHON=0; W_DOCS=0; W_OTHER_PIPER=""
for arg in "$@"; do
    case "$arg" in
        --dry-run)        DRY=1 ;;
        --yes|-y)         YES=1 ;;
        --with-whisper)   W_WHISPER=1 ;;
        --with-python)    W_PYTHON=1 ;;
        --with-documents) W_DOCS=1 ;;
        --all)            W_WHISPER=1; W_PYTHON=1; W_DOCS=1; W_OTHER_PIPER=1 ;;
        -h|--help)
            sed -n '2,/^# parts\. Safe/p' "$0" | sed 's/^# \{0,1\}//'
            exit 0 ;;
        *)
            say "Onbekende optie: $arg (zie --help)" "Unknown option: $arg (see --help)"
            exit 2 ;;
    esac
done

if [ "$(id -u)" = 0 ]; then
    say "Start dit script als jezelf, zonder sudo. Het vraagt zelf om sudo waar dat nodig is." \
        "Run this script as yourself, without sudo. It asks for sudo itself where needed."
    exit 1
fi

CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
HF_HUB="${HF_HOME:-$CACHE_HOME/huggingface}/hub"
PIPER_DIR="${VOXFOX_PIPER_DIR:-$HOME/.piper}"

# ── helpers ───────────────────────────────────────────────────────────────────
ask() {   # ask "vraag" "question" -> 0 for yes
    [ "$YES" = 1 ] && return 0
    local a
    read -rp "$(t "$1 [j/N] " "$2 [y/N] ")" a || return 1
    case "$a" in j|J|ja|Ja|y|Y|yes|Yes) return 0 ;; *) return 1 ;; esac
}

SUDO_OK=0
need_sudo() {
    [ "$SUDO_OK" = 1 ] && return 0
    [ "$DRY" = 1 ] && return 0
    say "Voor de systeembestanden is sudo nodig." "The system files need sudo."
    sudo -v && SUDO_OK=1
}

rm_user() {   # remove a file or folder in the home folder
    local p="$1"
    case "$p" in ""|/|"$HOME"|"$HOME/") return 0 ;; esac
    [ -e "$p" ] || [ -L "$p" ] || return 0
    if [ "$DRY" = 1 ]; then echo "  [dry-run] rm -rf $p"; return 0; fi
    echo "  - $p"
    rm -rf -- "$p"
}

rm_sys() {    # remove a system file or folder, with sudo
    local p="$1"
    case "$p" in ""|/|/usr|/usr/*/|/opt|/etc*) return 0 ;; esac
    [ -e "$p" ] || [ -L "$p" ] || return 0
    if [ "$DRY" = 1 ]; then echo "  [dry-run] sudo rm -rf $p"; return 0; fi
    need_sudo || return 1
    echo "  - $p"
    sudo rm -rf -- "$p"
}

is_ours() {   # a launcher file that belongs to VoxFox
    [ -f "$1" ] && grep -qi "voxfox" "$1" 2>/dev/null
}

docs_dir() {  # the VoxFox document library, as the settings name it
    local configured=""
    if [ -f "$CONFIG_HOME/voxfox/state.json" ] && command -v python3 >/dev/null; then
        configured=$(python3 -c '
import json, os, sys
try:
    d = json.load(open(sys.argv[1])).get("docs_dir") or ""
    print(os.path.expanduser(d))
except Exception:
    pass' "$CONFIG_HOME/voxfox/state.json" 2>/dev/null)
    fi
    if [ -n "$configured" ]; then
        # A folder picked in the settings is only taken when its name says
        # VoxFox: it could be a whole Documents folder.
        case "$(basename "$configured" | tr '[:upper:]' '[:lower:]')" in
            *voxfox*) echo "$configured" ;;
        esac
        return
    fi
    local docs=""
    if [ -f "$CONFIG_HOME/user-dirs.dirs" ]; then
        docs=$(sed -n 's/^XDG_DOCUMENTS_DIR="\(.*\)"$/\1/p' "$CONFIG_HOME/user-dirs.dirs" \
               | sed "s|\$HOME|$HOME|")
    fi
    echo "${docs:-$HOME/Documents}/VoxFox"
}

other_piper_dirs() {   # folders with Piper voices that are not VoxFox's own
    local roots=("$HOME" /usr/share/piper-voices /usr/share/piper /usr/local/share/piper /opt/piper)
    local r
    for r in "${roots[@]}"; do
        [ -d "$r" ] || continue
        find "$r" -xdev -maxdepth 6 \
            \( -path "$PIPER_DIR" -o -path "$DATA_HOME/voxfox" -o -path "$CONFIG_HOME/voxfox" \
               -o -path "$HF_HUB" -o -path "$HOME/.local/lib" -o -name .git \
               -o -name node_modules -o -path "$HOME/.local/share/Trash" \) -prune \
            -o -type f -name '*.onnx.json' -print 2>/dev/null
    done | while read -r j; do
        [ -f "${j%.json}" ] || continue
        # Files of an installed package are left to the package manager.
        if command -v dpkg >/dev/null && dpkg -S "${j%.json}" >/dev/null 2>&1; then continue; fi
        if command -v rpm >/dev/null && rpm -qf "${j%.json}" >/dev/null 2>&1; then continue; fi
        dirname "$j"
    done | sort -u
}

# ── collect what is there ─────────────────────────────────────────────────────
PKG=""
if command -v dpkg-query >/dev/null && \
   dpkg-query -W -f='${db:Status-Abbrev}' voxfox 2>/dev/null | grep -q '^[ir]'; then
    PKG=deb
elif command -v rpm >/dev/null && rpm -q voxfox >/dev/null 2>&1; then
    PKG=rpm
fi

SYS_PATHS=(
    /usr/lib/voxfox /usr/share/voxfox
    /usr/bin/voxfox /usr/bin/voxfox-quickshot
    /usr/local/bin/voxfox /usr/local/bin/voxfox-quickshot /usr/local/lib/voxfox
    /usr/local/share/voxfox /opt/voxfox /opt/VoxFox
    /usr/share/applications/voxfox.desktop /usr/local/share/applications/voxfox.desktop
    /usr/share/pixmaps/voxfox.png
    /usr/share/icons/hicolor/256x256/apps/voxfox.png
    /usr/share/icons/hicolor/scalable/apps/voxfox.svg
    /usr/share/polkit-1/actions/nl.voxfox.install-ollama.policy
)
# The old name of the screenshot helper, only when it is VoxFox's.
is_ours /usr/bin/quickshot && SYS_PATHS+=(/usr/bin/quickshot)

USER_PATHS=(
    "$CONFIG_HOME/voxfox" "$DATA_HOME/voxfox" "$CACHE_HOME/voxfox" "$PIPER_DIR"
    "$CONFIG_HOME/voxfox_state.json" "$CONFIG_HOME/voxfox_history.json"
    "$CONFIG_HOME/hover_speak_gui_state.json"
    "$HOME/.local/bin/voxfox" "$HOME/.local/bin/voxfox-quickshot"
)
for f in "$DATA_HOME"/applications/voxfox*.desktop "$CONFIG_HOME"/autostart/voxfox*.desktop \
         "$DATA_HOME"/icons/hicolor/*/apps/voxfox.png; do
    [ -e "$f" ] && USER_PATHS+=("$f")
done

HF_PATHS=()
for m in "$HF_HUB"/models--Systran--faster-whisper-* "$HF_HUB"/models--istupakov--parakeet-*; do
    [ -d "$m" ] && HF_PATHS+=("$m")
done

DOCS="$(docs_dir)"
mapfile -t OTHER_PIPER < <(other_piper_dirs)

PY_PKGS=()
if command -v python3 >/dev/null; then
    mapfile -t PY_PKGS < <(python3 - <<'PY' 2>/dev/null
import site, importlib.metadata as md
user = site.getusersitepackages()
for name in ("faster-whisper", "ctranslate2", "av", "sounddevice", "soundfile",
             "onnx-asr", "onnxruntime", "langdetect", "pytesseract"):
    try:
        loc = str(md.distribution(name).locate_file(""))
    except Exception:
        continue
    if loc.startswith(user):
        print(name)
PY
)
fi

# ── show the plan ─────────────────────────────────────────────────────────────
echo
say "VoxFox verwijderen" "Uninstall VoxFox"
echo "=================="
case "$PKG" in
    deb) say "Pakket: voxfox (deb), wordt verwijderd met apt purge" "Package: voxfox (deb), removed with apt purge" ;;
    rpm) say "Pakket: voxfox (rpm), wordt verwijderd met dnf of zypper" "Package: voxfox (rpm), removed with dnf or zypper" ;;
    *)   say "Geen VoxFox-pakket geïnstalleerd." "No VoxFox package installed." ;;
esac
say "Systeembestanden die er (nog) staan:" "System files that are (still) there:"
n=0; for p in "${SYS_PATHS[@]}"; do [ -e "$p" ] && { echo "  $p"; n=1; }; done
[ "$n" = 0 ] && say "  geen" "  none"
say "In je thuismap (instellingen, Piper-engine en alle VoxFox-stemmen, cache):" \
    "In your home folder (settings, Piper engine and all VoxFox voices, cache):"
n=0; for p in "${USER_PATHS[@]}"; do [ -n "$p" ] && [ -e "$p" ] && { echo "  $p"; n=1; }; done
[ "$n" = 0 ] && say "  geen" "  none"
say "Sneltoetsen van VoxFox (Super+Z, Super+X, ...)." "VoxFox's keyboard shortcuts (Super+Z, Super+X, ...)."
echo
say "Alleen als je dat kiest:" "Only if you choose so:"
[ "${#OTHER_PIPER[@]}" -gt 0 ] && {
    say "  Piper-stemmen van andere programma's:" "  Piper voices of other programs:"
    printf '    %s\n' "${OTHER_PIPER[@]}"; }
[ "${#HF_PATHS[@]}" -gt 0 ] && {
    say "  Whisper- en Parakeet-modellen (--with-whisper):" "  Whisper and Parakeet models (--with-whisper):"
    printf '    %s\n' "${HF_PATHS[@]}"; }
[ "${#PY_PKGS[@]}" -gt 0 ] && say "  Python-pakketten (--with-python): ${PY_PKGS[*]}" \
                                   "  Python packages (--with-python): ${PY_PKGS[*]}"
[ -n "$DOCS" ] && [ -d "$DOCS" ] && say "  Documentenbibliotheek (--with-documents): $DOCS" \
                                        "  Document library (--with-documents): $DOCS"
echo
say "Niet aangeraakt: Ollama, Tesseract, speech-dispatcher en pakketten van je pakketbeheer." \
    "Not touched: Ollama, Tesseract, speech-dispatcher and packages from your package manager."
echo

if [ "$DRY" = 0 ] && [ "$YES" = 0 ]; then
    read -rp "$(t "Doorgaan? Typ 'ja' om te bevestigen: " "Continue? Type 'yes' to confirm: ")" c
    case "$c" in ja|yes) ;; *) say "Gestopt, er is niets verwijderd." "Stopped, nothing was removed."; exit 0 ;; esac
fi

# The optional parts, asked one by one when not given as an option.
if [ "${#OTHER_PIPER[@]}" -gt 0 ] && [ -z "$W_OTHER_PIPER" ]; then
    if [ "$YES" = 0 ] && [ "$DRY" = 0 ] && \
       ask "Ook de Piper-stemmen van andere programma's hierboven verwijderen?" \
           "Also remove the Piper voices of other programs listed above?"; then
        W_OTHER_PIPER=1
    else
        W_OTHER_PIPER=0
    fi
fi
if [ "${#HF_PATHS[@]}" -gt 0 ] && [ "$W_WHISPER" = 0 ] && [ "$YES" = 0 ] && [ "$DRY" = 0 ]; then
    ask "Ook de Whisper- en Parakeet-modellen verwijderen?" \
        "Also remove the Whisper and Parakeet models?" && W_WHISPER=1
fi
if [ "${#PY_PKGS[@]}" -gt 0 ] && [ "$W_PYTHON" = 0 ] && [ "$YES" = 0 ] && [ "$DRY" = 0 ]; then
    ask "Ook de Python-pakketten van VoxFox verwijderen (${PY_PKGS[*]})?" \
        "Also remove VoxFox's Python packages (${PY_PKGS[*]})?" && W_PYTHON=1
fi
if [ -n "$DOCS" ] && [ -d "$DOCS" ] && [ "$W_DOCS" = 0 ] && [ "$YES" = 0 ] && [ "$DRY" = 0 ]; then
    ask "Ook je VoxFox-documenten verwijderen ($DOCS)? Dit kan niet ongedaan worden." \
        "Also remove your VoxFox documents ($DOCS)? This cannot be undone." && W_DOCS=1
fi

# ── 1. stop VoxFox ────────────────────────────────────────────────────────────
echo
say "== VoxFox stoppen ==" "== Stopping VoxFox =="
if pgrep -u "$(id -u)" -f 'voxfox_gtk\.py|/usr/bin/voxfox|voxfox-quickshot' >/dev/null 2>&1; then
    if [ "$DRY" = 1 ]; then echo "  [dry-run] pkill voxfox"
    else pkill -u "$(id -u)" -f 'voxfox_gtk\.py|/usr/bin/voxfox|voxfox-quickshot' || true; sleep 1; fi
fi

# ── 2. keyboard shortcuts ─────────────────────────────────────────────────────
say "== Sneltoetsen verwijderen ==" "== Removing keyboard shortcuts =="
if [ "$DRY" = 1 ]; then
    echo "  [dry-run] GNOME, Cinnamon, KDE, XFCE, LXQt"
else
    remove_shortcuts
fi

# ── 3. the package ────────────────────────────────────────────────────────────
say "== Pakket verwijderen ==" "== Removing the package =="
case "$PKG" in
    deb)
        if [ "$DRY" = 1 ]; then echo "  [dry-run] sudo apt-get purge -y voxfox"
        else need_sudo && sudo apt-get purge -y voxfox; fi ;;
    rpm)
        if [ "$DRY" = 1 ]; then echo "  [dry-run] sudo dnf remove -y voxfox"
        elif command -v dnf >/dev/null; then need_sudo && sudo dnf remove -y voxfox
        elif command -v zypper >/dev/null; then need_sudo && sudo zypper --non-interactive remove voxfox
        else need_sudo && sudo rpm -e voxfox; fi ;;
    *)  say "  geen pakket" "  no package" ;;
esac

# ── 4. what is left in the system ─────────────────────────────────────────────
say "== Overgebleven systeembestanden ==" "== Leftover system files =="
changed_sys=0
for p in "${SYS_PATHS[@]}"; do
    if [ -e "$p" ] || [ -L "$p" ]; then rm_sys "$p"; changed_sys=1; fi
done
if [ "$changed_sys" = 1 ] && [ "$DRY" = 0 ]; then
    command -v gtk-update-icon-cache >/dev/null && \
        sudo gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1
    command -v update-desktop-database >/dev/null && \
        sudo update-desktop-database /usr/share/applications >/dev/null 2>&1
fi

# ── 5. home folder: settings, Piper engine and voices, cache ─────────────────
say "== Instellingen, Piper en stemmen ==" "== Settings, Piper and voices =="
for p in "${USER_PATHS[@]}"; do [ -n "$p" ] && rm_user "$p"; done
[ "$DRY" = 0 ] && command -v update-desktop-database >/dev/null && \
    update-desktop-database "$DATA_HOME/applications" >/dev/null 2>&1

if [ "$W_OTHER_PIPER" = 1 ]; then
    say "== Piper-stemmen van andere programma's ==" "== Piper voices of other programs =="
    for d in "${OTHER_PIPER[@]}"; do
        # Only the voice files, not the whole folder: it may hold more.
        for j in "$d"/*.onnx.json; do
            [ -f "$j" ] || continue
            case "$d" in "$HOME"/*) rm_user "${j%.json}"; rm_user "$j" ;;
                                *)  rm_sys "${j%.json}";  rm_sys "$j" ;; esac
        done
    done
fi

# ── 6. optional parts ─────────────────────────────────────────────────────────
if [ "$W_WHISPER" = 1 ] && [ "${#HF_PATHS[@]}" -gt 0 ]; then
    say "== Whisper- en Parakeet-modellen ==" "== Whisper and Parakeet models =="
    for p in "${HF_PATHS[@]}"; do rm_user "$p"; done
fi

if [ "$W_PYTHON" = 1 ] && [ "${#PY_PKGS[@]}" -gt 0 ]; then
    say "== Python-pakketten ==" "== Python packages =="
    if [ "$DRY" = 1 ]; then
        echo "  [dry-run] python3 -m pip uninstall -y ${PY_PKGS[*]}"
    else
        python3 -m pip uninstall -y --break-system-packages "${PY_PKGS[@]}" 2>/dev/null || \
        python3 -m pip uninstall -y "${PY_PKGS[@]}"
    fi
fi

if [ "$W_DOCS" = 1 ] && [ -n "$DOCS" ] && [ -d "$DOCS" ]; then
    say "== Documentenbibliotheek ==" "== Document library =="
    rm_user "$DOCS"
fi

# ── done ──────────────────────────────────────────────────────────────────────
echo
if [ "$DRY" = 1 ]; then
    say "Dit was een proef: er is niets verwijderd." "This was a dry run: nothing was removed."
else
    say "Klaar. VoxFox is verwijderd." "Done. VoxFox has been removed."
    say "Log een keer uit en weer in, dan zijn ook de sneltoetsen helemaal weg." \
        "Log out and in once, so the shortcuts are fully gone as well."
fi
}

# ── removing the shortcuts, per desktop ──────────────────────────────────────
remove_shortcuts() {
    # GNOME, Cinnamon, KDE and LXQt through one small Python helper; only
    # entries whose command starts with "voxfox" are removed.
    if command -v python3 >/dev/null; then
        python3 - <<'PY' 2>/dev/null || true
import os, re

def gio():
    try:
        import gi
        gi.require_version("Gio", "2.0")
        from gi.repository import Gio
        return Gio
    except Exception:
        return None

Gio = gio()
LEGACY = ["voxfox-read", "voxfox-stop", "voxfox-voice", "voxfox-whisper", "voxfox-ocr"]

def reset(Gio, schema, path):
    s = Gio.Settings.new_with_path(schema, path)
    for k in ("name", "command", "binding"):
        s.reset(k)

if Gio:
    src = Gio.SettingsSchemaSource.get_default()
    # GNOME: a list of paths.
    if src and src.lookup("org.gnome.settings-daemon.plugins.media-keys", True):
        SCHEMA = "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding"
        PREFIX = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/"
        base = Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys")
        paths = list(base.get_strv("custom-keybindings"))
        keep = []
        for p in paths:
            cmd = Gio.Settings.new_with_path(SCHEMA, p).get_string("command")
            if cmd.strip().startswith("voxfox") or p.rstrip("/").split("/")[-1] in LEGACY:
                reset(Gio, SCHEMA, p)
                print("  - GNOME:", cmd or p)
            else:
                keep.append(p)
        if keep != paths:
            base.set_strv("custom-keybindings", keep)
    # Cinnamon: a list of slot names.
    if src and src.lookup("org.cinnamon.desktop.keybindings", True):
        SCHEMA = "org.cinnamon.desktop.keybindings.custom-keybinding"
        base = Gio.Settings.new("org.cinnamon.desktop.keybindings")
        names = list(base.get_strv("custom-list"))
        keep = []
        for n in names:
            p = f"/org/cinnamon/desktop/keybindings/custom-keybindings/{n}/"
            cmd = Gio.Settings.new_with_path(SCHEMA, p).get_string("command")
            if cmd.strip().startswith("voxfox") or n in LEGACY:
                reset(Gio, SCHEMA, p)
                print("  - Cinnamon:", cmd or n)
            else:
                keep.append(n)
        if keep != names:
            base.set_strv("custom-list", keep)
    Gio.Settings.sync()

def drop_sections(path, is_ours):
    """Remove the [sections] of an ini-like file for which is_ours(name, body)."""
    if not os.path.isfile(path):
        return
    out, cur, body, removed = [], None, [], []
    def flush():
        if cur is None:
            out.extend(body)
        elif is_ours(cur, "".join(body)):
            removed.append(cur)
        else:
            out.extend(body)
    for line in open(path, encoding="utf-8", errors="replace").readlines():
        m = re.match(r"^\[(.+)\]\s*$", line)
        if m:
            flush()
            cur, body = m.group(1), [line]
        else:
            body.append(line)
    flush()
    if removed:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(out)
        for r in removed:
            print("  -", os.path.basename(path) + ":", r)

cfg = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
# KDE: one group per launcher, voxfox-<key>.desktop.
drop_sections(os.path.join(cfg, "kglobalshortcutsrc"),
              lambda name, body: name.lower().startswith("voxfox"))
# LXQt: a section per shortcut, with Exec=voxfox ...
drop_sections(os.path.join(cfg, "lxqt", "globalkeyshortcuts.conf"),
              lambda name, body: re.search(r"^Exec=\s*voxfox", body, re.M) is not None)
PY
    fi

    # KDE: let the menu cache forget the launchers.
    for b in kbuildsycoca6 kbuildsycoca5; do
        command -v "$b" >/dev/null && { "$b" >/dev/null 2>&1 || true; break; }
    done

    # XFCE: xfconf properties whose value starts with "voxfox".
    if command -v xfconf-query >/dev/null; then
        xfconf-query -c xfce4-keyboard-shortcuts -l -v 2>/dev/null | \
        while read -r prop value; do
            case "$value" in
                voxfox*)
                    xfconf-query -c xfce4-keyboard-shortcuts -p "$prop" -r 2>/dev/null && \
                        echo "  - XFCE: $value" ;;
            esac
        done
    fi
}

# Everything is read before anything runs: the package removal deletes this
# file when it was installed with VoxFox.
main "$@"
