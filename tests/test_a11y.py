"""Tests for voxfox_core.a11y's Xlib-based mouse position query. No live X
server needed: the DISPLAY-unset case is testable purely by clearing the
environment variable, and the (0,0)-trust fix is testable by mocking the
Xlib call itself.
"""

import voxfox_core.pointer as pointer


def test_get_mouse_pos_xlib_raises_immediately_without_display(monkeypatch):
    """Regression: with $DISPLAY unset (a pure Wayland session with no
    XWayland), every hover poll used to attempt a fresh Xlib connection
    anyway -- roughly 6-7 times a second, forever -- before falling
    through to xdotool. Now it's remembered after the first check."""
    monkeypatch.delenv("DISPLAY", raising=False)
    monkeypatch.setattr(pointer._xlib, "unavailable", False)
    monkeypatch.setattr(pointer._xlib, "conn", None)

    connect_attempts = []
    if pointer._HAVE_XLIB:
        def fake_display(*a, **kw):
            connect_attempts.append(1)
            raise RuntimeError("should never be called")
        monkeypatch.setattr(pointer._xlib_display, "Display", fake_display)

    import pytest
    for _ in range(5):
        with pytest.raises(Exception):
            pointer._get_mouse_pos_xlib()

    assert connect_attempts == []
    assert pointer._xlib.unavailable is True


def test_get_mouse_pos_xlib_retries_when_display_is_set_but_unreachable(
        monkeypatch):
    """A $DISPLAY that is set but points at nothing (or a connection that
    broke mid-session) is a different case from "no server at all", and
    should keep being retried -- the server could still come back."""
    monkeypatch.setenv("DISPLAY", ":199")  # does not exist
    monkeypatch.setattr(pointer._xlib, "unavailable", False)
    monkeypatch.setattr(pointer._xlib, "conn", None)

    if not pointer._HAVE_XLIB:
        return  # nothing to test without python-xlib installed

    attempts = []

    class _FailingDisplay:
        def __init__(self, *a, **kw):
            attempts.append(1)
            raise pointer._XlibDisplayError(":199", "connection refused")

    monkeypatch.setattr(pointer._xlib_display, "Display", _FailingDisplay)

    import pytest
    for _ in range(4):
        with pytest.raises(Exception):
            pointer._get_mouse_pos_xlib()

    assert len(attempts) == 4  # retried every time, never gave up
    assert pointer._xlib.unavailable is False


def test_get_mouse_pos_trusts_a_genuine_zero_zero_from_xlib(monkeypatch):
    """Regression: get_mouse_pos() used to treat *any* (0, 0) result the
    same as a failure and fall through to xdotool anyway -- a heuristic
    that only ever made sense for xdotool's own design, where (0, 0) is
    indistinguishable from "it didn't work". The Xlib path raises on real
    failure, so a plain return is trustworthy even when it's (0, 0)."""
    monkeypatch.setattr(pointer, "_get_mouse_pos_xlib", lambda: (0, 0))
    xdotool_called = []
    monkeypatch.setattr(pointer, "_get_mouse_pos_xdotool",
                        lambda: (xdotool_called.append(1), (9, 9))[1])

    assert pointer.get_mouse_pos() == (0, 0)
    assert xdotool_called == []


def test_get_mouse_pos_falls_back_to_xdotool_on_xlib_failure(monkeypatch):
    def boom():
        raise RuntimeError("no connection")
    monkeypatch.setattr(pointer, "_get_mouse_pos_xlib", boom)
    monkeypatch.setattr(pointer, "_get_mouse_pos_xdotool", lambda: (5, 6))

    assert pointer.get_mouse_pos() == (5, 6)


# ── VoxFox's own windows (read without AT-SPI) ────────────────────────────

def test_own_window_text_is_used_and_at_spi_is_not_asked(monkeypatch):
    import voxfox_core.a11y as a
    monkeypatch.setattr(a._hover, "own_window_reader", lambda x, y: "Voorlezen")
    monkeypatch.setattr(pointer, "get_window_at", lambda x, y: (_ for _ in ()).throw(
        AssertionError("AT-SPI path must not run")))
    assert a.get_text_at(10, 20) == "Voorlezen"


def test_nothing_to_say_on_our_window_stays_silent(monkeypatch):
    import voxfox_core.a11y as a
    monkeypatch.setattr(a._hover, "own_window_reader", lambda x, y: "")
    monkeypatch.setattr(pointer, "get_window_at", lambda x, y: (_ for _ in ()).throw(
        AssertionError("AT-SPI path must not run")))
    assert a.get_text_at(10, 20) == ""


def test_other_windows_still_go_through_at_spi(monkeypatch):
    import voxfox_core.a11y as a
    import sys
    import types
    asked = []
    fake = types.SimpleNamespace(Registry=types.SimpleNamespace(getDesktop=lambda n: []))
    monkeypatch.setitem(sys.modules, "pyatspi", fake)
    monkeypatch.setattr(a._hover, "own_window_reader", lambda x, y: None)
    monkeypatch.setattr(a, "get_window_at", lambda x, y: asked.append((x, y)) or None)
    a.get_text_at(10, 20)
    assert asked == [(10, 20)]


# ── AT-SPI events from VoxFox itself ──────────────────────────────────────

def _event(pid, detail1=1, type_="object:state-changed:focused"):
    import types
    app = types.SimpleNamespace(get_process_id=lambda: pid, name="voxfox")
    return types.SimpleNamespace(host_application=app, detail1=detail1, type=type_,
                                 source=None)


def test_events_from_our_own_windows_are_ignored(monkeypatch):
    # Answering them meant asking ourselves over AT-SPI from our own main
    # thread: the window froze and speech lagged a row behind.
    import os
    import voxfox_core.a11y as a
    monkeypatch.setattr(a._hover, "running", True)
    touched = []
    monkeypatch.setattr(a, "_node_text", lambda n: touched.append(n) or "x")
    assert a.event_from_self(_event(os.getpid()))
    assert not a.event_from_self(_event(os.getpid() + 1))
    a._on_focus_event(_event(os.getpid()))
    a._on_selection_event(_event(os.getpid()))
    assert touched == []


def test_an_event_without_application_is_not_ours():
    import types
    import voxfox_core.a11y as a
    assert not a.event_from_self(types.SimpleNamespace(host_application=None))


# ── Which window is read: the one under the pointer, and on screen ────────

class _State:
    def __init__(self, *flags):
        self.flags = set(flags)

    def contains(self, f):
        return f in self.flags


class _Win:
    def __init__(self, name, *flags):
        self.name = name
        self._state = _State(*flags)

    def getState(self):
        return self._state


class _App:
    def __init__(self, name, pid, windows=()):
        self.name = name
        self.pid = pid
        self.windows = list(windows)
        self.childCount = len(self.windows)
        self.asked = 0

    def get_process_id(self):
        return self.pid

    def getChildAtIndex(self, i):
        return self.windows[i]


def _fake_atspi(monkeypatch, apps):
    import sys
    import types
    fake = types.SimpleNamespace(
        STATE_SHOWING="showing", STATE_ICONIFIED="iconified",
        Registry=types.SimpleNamespace(getDesktop=lambda n: apps))
    monkeypatch.setitem(sys.modules, "pyatspi", fake)


def test_minimized_windows_are_not_asked(monkeypatch):
    import voxfox_core.a11y as a
    _fake_atspi(monkeypatch, [])
    app = _App("firefox", 5, [_Win("klein", "iconified", "showing"),
                              _Win("zichtbaar", "showing"),
                              _Win("andere werkplek")])
    got = a._windows_to_query(app, strict=True)
    assert [w.name for w in got] == ["zichtbaar"]


def test_app_without_window_states_is_still_asked_when_x_says_it_is_on_top(monkeypatch):
    import voxfox_core.a11y as a
    _fake_atspi(monkeypatch, [])
    app = _App("oud-programma", 5, [_Win("hoofdvenster")])
    assert len(a._windows_to_query(app, strict=False)) == 1
    assert a._windows_to_query(app, strict=True) == []


def test_title_from_x_picks_the_right_window_of_one_program(monkeypatch):
    import voxfox_core.a11y as a
    _fake_atspi(monkeypatch, [])
    app = _App("firefox", 5, [_Win("Nieuws", "showing"), _Win("Weer", "showing")])
    got = a._windows_to_query(app, title="Weer")
    assert [w.name for w in got] == ["Weer"]


def _wire(monkeypatch, info, apps, asked, active=None):
    import voxfox_core.a11y as a
    _fake_atspi(monkeypatch, apps)
    monkeypatch.setattr(a._hover, "own_window_reader", lambda x, y: None)
    monkeypatch.setattr(a, "window_at_pointer", lambda: info)
    monkeypatch.setattr(a, "get_active_pid", lambda: active)

    def fake_query(app, x, y, title=None, strict=False):
        asked.append(app.name)
        return "tekst van " + app.name if app.name in ("popup", "onder") else ""
    monkeypatch.setattr(a, "_query_app", fake_query)
    return a


def test_covered_or_other_programs_with_windows_are_not_read(monkeypatch):
    from voxfox_core.pointer import WindowInfo
    asked = []
    info = WindowInfo(1, "boven", True, frozenset({1, 2}), frozenset())
    apps = [_App("boven", 1), _App("onder", 2)]
    a = _wire(monkeypatch, info, apps, asked)
    assert a.get_text_at(5, 5) == ""
    assert asked == ["boven"]          # "onder" has a window of its own: skipped


def test_program_without_window_may_answer_for_a_popup(monkeypatch):
    from voxfox_core.pointer import WindowInfo
    asked = []
    info = WindowInfo(1, "boven", True, frozenset({1, 2}), frozenset())
    apps = [_App("boven", 1), _App("popup", 9)]
    a = _wire(monkeypatch, info, apps, asked)
    assert a.get_text_at(5, 5) == "tekst van popup"


def test_programs_with_only_minimized_windows_are_never_read(monkeypatch):
    from voxfox_core.pointer import WindowInfo
    asked = []
    info = WindowInfo(None, None, False, frozenset({2}), frozenset({2}))
    apps = [_App("onder", 2)]
    a = _wire(monkeypatch, info, apps, asked)
    assert a.get_text_at(5, 5) == ""
    assert asked == []


def test_active_window_is_no_stand_in_for_the_window_under_the_pointer(monkeypatch):
    # Pointer on the desktop (nothing under it), another program is active:
    # nothing may be read from the active program's window.
    from voxfox_core.pointer import WindowInfo
    asked = []
    info = WindowInfo(None, None, False, frozenset({3}), frozenset())
    apps = [_App("actief", 3)]
    a = _wire(monkeypatch, info, apps, asked, active=3)
    called = []
    monkeypatch.setattr(a, "_query_app",
                        lambda app, x, y, title=None, strict=False:
                        called.append(strict) or "")
    a.get_text_at(5, 5)
    assert called == [True]    # strict: only windows that are on screen
