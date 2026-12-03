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

"""voxfox_core.pointer — Where the mouse is and which window is under it
(python-xlib when available, xdotool otherwise).
"""

import subprocess, os, threading
from typing import NamedTuple, Optional


# Optional: python-xlib avoids spawning a subprocess for the pointer-position
# query that hover mode makes every HOVER_POLL seconds -- by far the hottest
# of the xdotool calls in this file. Recommended, not required: everything
# here falls back to the xdotool subprocess this always used, so a system
# without python3-xlib installed behaves exactly as before.
try:
    from Xlib import X as _X
    from Xlib import display as _xlib_display
    from Xlib.error import DisplayConnectionError as _XlibDisplayError
    _HAVE_XLIB = True
except Exception:
    _HAVE_XLIB = False

class _XlibState:
    """The python-xlib connection used for the pointer position.

    conn         lazily connected; a plain X11 socket, reused across calls
    unavailable  set once there is definitively no X server to try
                 (DISPLAY unset) -- distinct from a connection that merely
                 broke, which is worth retrying since the server could
                 come back
    """

    def __init__(self):
        self.conn = None
        self.unavailable = False


_xlib = _XlibState()

# A python-xlib connection is not safe to share across threads. The hover
# thread (pointer position, window under the pointer) and the main thread
# (voxfox_ui.selfread, reading VoxFox's own windows) both use this one, and
# selfread can still be busy when the hover thread stops waiting for it. So
# every use of the connection holds xlib_lock.
xlib_lock = threading.RLock()


def get_xlib_display():
    """The cached Xlib connection, (re)connecting if it isn't open yet.
    None when python-xlib isn't installed, or there's definitively no X
    server to reach (DISPLAY unset -- a pure Wayland session with no
    XWayland), or the connection attempt itself failed for some other,
    possibly transient reason. Callers fall back to xdotool in every case."""
    if not _HAVE_XLIB or _xlib.unavailable:
        return None
    if _xlib.conn is None:
        try:
            _xlib.conn = _xlib_display.Display()
        except Exception:
            return None
    return _xlib.conn


def _get_mouse_pos_xlib():
    """Pointer position via a live Xlib connection: one small round-trip
    over an already-open socket, versus xdotool's fork+exec+argv-parse for
    the same QueryPointer request. Raises on any failure so the caller can
    fall back; also drops the cached connection on a connection-level
    error, so a later call reconnects instead of repeating a dead one --
    unless there is clearly no X server at all to reconnect to, which is
    remembered so we stop trying for the rest of this process."""
    if not os.environ.get("DISPLAY"):
        # Xlib.display.Display() with no argument reads $DISPLAY once, at
        # connect time; with it unset there is nothing to retry, ever, for
        # the life of this process. This is what actually happens on a
        # pure Wayland session with no XWayland.
        _xlib.unavailable = True
        raise RuntimeError("no DISPLAY set")
    with xlib_lock:
        return _query_pointer_locked()


def _query_pointer_locked():
    d = get_xlib_display()
    if d is None:
        raise RuntimeError("no Xlib connection available")
    try:
        p = d.screen().root.query_pointer()
        return p.root_x, p.root_y
    except _XlibDisplayError:
        _xlib.conn = None
        raise
    except Exception:
        # Anything else (a stale connection after the X server restarted,
        # for instance) -- drop it too, so the next call tries fresh.
        _xlib.conn = None
        raise


def _get_mouse_pos_xdotool():
    """The original implementation, kept as-is as the fallback path."""
    try:
        r = subprocess.run(["xdotool", "getmouselocation", "--shell"],
                           capture_output=True, text=True, timeout=1.0)
        pos = {}
        for line in r.stdout.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                pos[k] = v.strip()
        x, y = int(pos.get("X", 0)), int(pos.get("Y", 0))
        if (x, y) != (0, 0):
            return x, y
    except Exception:
        pass
    # Wayland fallback: AT-SPI sometimes reports pointer position via the
    # event controller, but there's no portable subprocess for it. Returning
    # (0,0) means hover-mode is effectively disabled, which the GUI surfaces.
    return (0, 0)


# ── Mouse + window helpers ────────────────────────────────────────────────────
def get_mouse_pos():
    # xdotool (or, when available, the faster Xlib path below) works on X11
    # and on XWayland; on pure Wayland it returns 0,0.
    try:
        return _get_mouse_pos_xlib()
    except Exception:
        pass
    return _get_mouse_pos_xdotool()


def get_active_pid():
    try:
        r = subprocess.run(["xdotool", "getactivewindow", "getwindowpid"],
                           capture_output=True, text=True, timeout=1.0)
        if r.returncode == 0:
            return int(r.stdout.strip())
    except Exception:
        pass
    return None


def get_window_at(x, y):
    """Return the X11 window ID at (x, y) using xdotool."""
    try:
        r = subprocess.run(
            ["xdotool", "getmouselocation", "--shell"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=1.0)
        for line in r.stdout.splitlines():
            if line.startswith("WINDOW="):
                val = line.split("=", 1)[1].strip()
                return int(val) if val and val != "0" else None
    except Exception:
        pass
    return None


def get_pid_for_window(win_id):
    """Return the PID owning a given X11 window ID."""
    try:
        r = subprocess.run(
            ["xdotool", "getwindowpid", str(win_id)],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, timeout=1.0)
        if r.returncode == 0:
            return int(r.stdout.strip())
    except Exception:
        pass
    return None


# ── The window under the pointer ──────────────────────────────────────────────
class WindowInfo(NamedTuple):
    """What the X server says about the window under the pointer.

    pid          process that owns it, or None when it does not say
    title        the window title (_NET_WM_NAME), or None
    managed      True for a normal window the window manager lists; False for
                 a menu, tooltip, panel or the desktop (nothing lists those)
    window_pids  processes that own a normal window at all (also minimized)
    hidden_pids  processes whose windows are all minimized or on another
                 workspace: nothing of theirs is on screen
    """
    pid: Optional[int]
    title: Optional[str]
    managed: bool
    window_pids: frozenset
    hidden_pids: frozenset


def _x_prop(d, win, name):
    """The value list of a window property, or None."""
    try:
        p = win.get_full_property(d.intern_atom(name), _X.AnyPropertyType)
    except Exception:
        return None
    if p is None:
        return None
    v = p.value
    if isinstance(v, (bytes, bytearray, str)):
        return v
    return list(v)


def _x_title(d, win):
    for name in ("_NET_WM_NAME", "WM_NAME"):
        v = _x_prop(d, win, name)
        if isinstance(v, (bytes, bytearray)) and v:
            return bytes(v).decode("utf-8", "replace")
        if isinstance(v, str) and v:
            return v
    return None


def _x_pid(d, win, depth=2):
    """_NET_WM_PID of a window, or of one of its children (a menu or
    popup often carries it on a child, not on the outer window)."""
    v = _x_prop(d, win, "_NET_WM_PID")
    if v:
        return int(v[0])
    if depth > 0:
        try:
            for c in win.query_tree().children:
                pid = _x_pid(d, c, depth - 1)
                if pid:
                    return pid
        except Exception:
            pass
    return None


def _find_client(win, wanted, depth=2):
    """The id of the window in `wanted` that is `win` itself or sits just
    below it (the window manager's frame holds the real window)."""
    if win.id in wanted:
        return win.id
    if depth == 0:
        return None
    try:
        children = win.query_tree().children
    except Exception:
        return None
    for c in children:
        found = _find_client(c, wanted, depth - 1)
        if found:
            return found
    return None


def window_at_pointer() -> Optional[WindowInfo]:
    """The window the pointer is on right now, as the X server stacks them.

    A minimized window or one on another workspace is not mapped, so the
    server never returns it here; neither does a window that another
    window covers. Asks about the pointer itself, so call it when the
    pointer is at rest (hover reading only looks once it has been).

    None when python-xlib is missing or the answer is unclear; the caller
    then has to make do with get_window_at()."""
    if not _HAVE_XLIB or not os.environ.get("DISPLAY"):
        return None
    with xlib_lock:
        return _window_at_pointer_locked()


def _window_at_pointer_locked():
    try:
        d = get_xlib_display()
        if d is None:
            return None
        root = d.screen().root
        child = root.query_pointer().child
        listed = _x_prop(d, root, "_NET_CLIENT_LIST") or []
        current = _x_prop(d, root, "_NET_CURRENT_DESKTOP")
        current = current[0] if current else None
        hidden_atom = d.intern_atom("_NET_WM_STATE_HIDDEN")

        visible, away_pids = set(), set()
        for xid in listed:
            win = d.create_resource_object("window", xid)
            pid = _x_pid(d, win, depth=0)
            if not pid:
                continue
            state = _x_prop(d, win, "_NET_WM_STATE") or []
            desk = _x_prop(d, win, "_NET_WM_DESKTOP")
            away = hidden_atom in state or (
                current is not None and desk and desk[0] not in (current, 0xFFFFFFFF))
            (away_pids if away else visible).add(pid)
        window_pids = frozenset(visible | away_pids)
        hidden_pids = frozenset(away_pids - visible)

        if not child or child == 0:
            return WindowInfo(None, None, False, window_pids, hidden_pids)
        top = d.create_resource_object("window", child)
        client = _find_client(top, set(listed)) if listed else None
        if client is not None:
            win = d.create_resource_object("window", client)
            return WindowInfo(_x_pid(d, win, depth=0), _x_title(d, win), True,
                              window_pids, hidden_pids)
        if not listed:
            # No window manager that lists windows: the window itself.
            pid = _x_pid(d, top)
            return WindowInfo(pid, _x_title(d, top), bool(pid),
                              window_pids, hidden_pids)
        # Something no window manager lists: a menu, tooltip, panel, desktop.
        return WindowInfo(_x_pid(d, top), None, False, window_pids, hidden_pids)
    except Exception:
        # The connection may have died; the next call reconnects.
        _xlib.conn = None
        return None


# VoxFox's own windows are read without AT-SPI (see voxfox_ui.selfread):
# GTK 4 reports positions relative to its windows, so hit-testing VoxFox
# by screen position through AT-SPI found nothing. The front-end registers
# a reader that returns None when (x, y) is not on a VoxFox window.


__all__ = [
    "get_mouse_pos",
    "get_active_pid",
    "get_window_at",
    "get_pid_for_window",
    "get_xlib_display",
    "xlib_lock",
    "window_at_pointer",
    "WindowInfo",
]
