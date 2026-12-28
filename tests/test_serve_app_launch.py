"""An installed agent picked and asked in the desktop app, through the real
window: the status bar's menu starts it and names it, a sentence after ``:``
and a question about an element come back as edits that glow, the app shows it
working and cancels it, what it asks stands in a panel that no stray key
answers, and what goes wrong is said. The agent is ``tests/acp_agent.py``."""

from __future__ import annotations

import os

import pytest

pytest.importorskip("starlette")
pytest.importorskip("uvicorn")
pytest.importorskip("websockets.sync.client")
pytest.importorskip("acp")

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from grafli import agentline, controls  # noqa: E402
from grafli.constants import _CTRL_MOD  # noqa: E402
from tests.test_serve_app_agent import App, _wait  # noqa: E402
from tests.test_serve_launch import (Installed, alive,  # noqa: E402
                                     wait)

CTRL = _CTRL_MOD  # the Control key, on a Mac too
SHIFT = Qt.KeyboardModifier.ShiftModifier


@pytest.fixture
def installed(tmp_path, monkeypatch):
    return Installed(tmp_path, monkeypatch)


@pytest.fixture
def app(tmp_path, installed):
    a = App(tmp_path)
    yield a
    a.close()
    # Closing the window ends what it started.
    wait(lambda: not any(map(alive, installed.pids())), "the agent ending")


def _menu(app) -> dict:
    app.agent.chip._fill_menu()
    return {a.text(): a for a in app.agent.chip.menu().actions() if a.text()}


def _pick(app, title="Gemini CLI"):
    _menu(app)[title].trigger()
    _wait(lambda: app.agent.starting is None, what="the start")


def _esc(app):
    QTest.keyClick(app.agent.line.edit, Qt.Key.Key_Escape)


def _opened(monkeypatch) -> list:
    shown = []
    monkeypatch.setattr(agentline.QMenu, "popup",
                        lambda self, *a: shown.append(self))
    return shown


# ── Picking one ──

def test_g_a_opens_the_menu_and_the_agent_picked_is_started_and_named(
        app, monkeypatch):
    shown = _opened(monkeypatch)
    QTest.keyClick(app.view, Qt.Key.Key_G)
    QTest.keyClick(app.view, Qt.Key.Key_A)
    assert shown == [app.agent.chip.menu()]
    item = _menu(app)["Gemini CLI"]
    item.trigger()
    assert app.agent.chip.text() == "✦ Gemini CLI · starting"
    _wait(lambda: app.agent.chip.text() == "✦ Gemini CLI", what="the name")
    assert "Gemini CLI is ready" in app.toast()
    menu = _menu(app)
    assert menu["Gemini CLI"].isChecked() and not menu["Claude"].isChecked()
    menu["Stop Gemini CLI"].trigger()
    _wait(lambda: app.agent.chip.text() == "✦ Gemini CLI · gone")
    assert app.agent.host is not None


def test_with_none_installed_the_app_says_what_is_missing(app, installed):
    for name in ("gemini", "claude-agent-acp"):
        (installed.bin / name).unlink()
    menu = _menu(app)
    menu["Gemini CLI (not installed)"].trigger()
    assert app.toast() == ("Gemini CLI is not installed: npm install -g "
                           "@google/gemini-cli")
    menu["Claude (not installed)"].trigger()
    assert "npm install -g @agentclientprotocol/claude-agent-acp" in app.toast()
    assert app.agent.running is None and app.agent.host is None


def test_the_agent_picked_last_is_started_by_the_line_and_hears_what_waited(
        app, installed):
    agentline.save_agent("claude")
    app.colon()
    assert app.agent.starting == "Claude"
    assert app.agent.line.where.text() == "grafli line → applied · plain " \
                                          "language → Claude, starting"
    app.type("add a cache between a and b")
    assert app.toast() == "Sent once Claude is ready"
    _wait(lambda: app.agent.marked_ids() == ["cache"], what="the edit")
    assert app.agent.chip.text() == "✦ Claude"
    # Stopped by hand, it is not started again behind the user's back.
    app.agent.stop_agent()
    _wait(lambda: not app.agent.seat["present"])
    app.colon()
    assert app.agent.starting is None
    _esc(app)


# ── Asking, working, cancelling ──

def test_a_sentence_and_a_question_about_an_element_come_back_as_edits(
        app, installed):
    _pick(app)
    app.colon()
    assert "plain language → Gemini CLI" in app.agent.line.where.text()
    app.type("add a cache between a and b")
    _wait(lambda: app.agent.marked_ids() == ["cache"], what="the edit")
    assert "Gemini CLI: +1 box" in app.toast()
    _wait(lambda: app.agent.working() is None)
    QTest.keyClick(app.view, Qt.Key.Key_U, SHIFT)
    _wait(lambda: app.win.board.box_by_id("cache") is None)

    app.select("a")
    QTest.keyClick(app.view, Qt.Key.Key_A, SHIFT)
    assert app.agent.line.about == "a"
    app.type("add a cache here")
    _wait(lambda: app.agent.marked_ids() == ["cache"], what="the edit")
    prompt = installed.saw("session/prompt")[1]["params"]["prompt"][0]["text"]
    assert "about its element a" in prompt


def test_a_big_change_waits_as_a_proposal(app):
    _pick(app)
    app.agent.ask("six boxes")
    _wait(lambda: app.agent.proposal is not None, what="the proposal")
    assert app.agent.banner().startswith("✦ Gemini CLI proposes 6 changes")
    QTest.keyClick(app.view, Qt.Key.Key_Return)
    _wait(lambda: app.win.board.box_by_id("n5") is not None)


def test_the_working_line_stays_until_shift_x_cancels(app, installed):
    _pick(app)
    app.agent.ask("wait")
    _wait(lambda: app.agent.working())
    assert app.agent.working() == ("✦ Gemini CLI is working on: wait · "
                                   "Shift+X cancels")
    assert "Cancel the request" in _menu(app)
    QTest.keyClick(app.view, Qt.Key.Key_X, SHIFT)
    _wait(lambda: app.agent.working() is None, what="the end")
    _wait(lambda: app.toast() == "Cancelled the request")
    assert installed.saw("cancelled")
    QTest.keyClick(app.view, Qt.Key.Key_X, SHIFT)
    assert "works on nothing" in app.toast()


def test_an_answer_in_words_stays_until_it_is_closed(app):
    _pick(app)
    app.agent.ask("what is on the board?")
    panel = app.agent.panel
    _wait(panel.isVisible, what="the answer")
    assert panel.head.text() == "✦ Gemini CLI:"
    assert panel.detail.toPlainText() == "Let me see. Two boxes, one arrow."
    assert panel.close_button.isVisible() and not panel.allow.isVisible()
    QTest.keyClick(app.view, Qt.Key.Key_Escape)
    assert not panel.isVisible()


# ── What it asks ──

@pytest.mark.parametrize("how, chosen", [
    ("allow key", "once"), ("refuse key", "no"),
    ("allow button", "once"), ("refuse button", "no")])
def test_a_question_waits_for_its_own_keys_or_buttons(app, installed, how,
                                                      chosen):
    _pick(app)
    app.agent.ask("read the notes")
    panel = app.agent.panel
    _wait(panel.isVisible, what="the question")
    assert panel.head.text() == "✦ Gemini CLI asks to read: notes.txt"
    assert "/etc/notes.txt" in panel.detail.toPlainText()
    assert "waiting for your answer" in app.agent.working()
    # Keys typed for the canvas answer nothing, nor does Esc.
    for key in (Qt.Key.Key_Return, Qt.Key.Key_Y, Qt.Key.Key_Space,
                Qt.Key.Key_Escape, Qt.Key.Key_Tab):
        QTest.keyClick(app.view, key)
    assert panel.isVisible() and not installed.saw("answer")
    if how == "allow key":
        QTest.keyClick(app.view, Qt.Key.Key_Return, CTRL)
    elif how == "refuse key":
        QTest.keyClick(app.view, Qt.Key.Key_Escape, SHIFT)
    else:
        button = panel.allow if how == "allow button" else panel.refuse
        QTest.mouseClick(button, Qt.MouseButton.LeftButton)
    _wait(lambda: panel.isVisible() and panel.question is None,
          what="the answer in words")
    assert panel.detail.toPlainText() == f"answer: {chosen}"


def test_the_standard_scheme_has_it_all_on_the_agent_menu(app, monkeypatch):
    app.win.set_control_scheme(controls.STANDARD)
    try:
        shown = _opened(monkeypatch)
        run = app.view.std_run
        run("agent_pick")
        assert shown
        _pick(app)
        app.agent.ask("read the notes")
        panel = app.agent.panel
        _wait(panel.isVisible, what="the question")
        assert panel.allow.text() == "Allow once"
        run("agent_refuse")
        _wait(lambda: panel.isVisible() and panel.question is None)
        assert panel.detail.toPlainText() == "answer: no"
        app.agent.ask("wait")
        _wait(lambda: app.agent.working())
        assert "Agent ▸ Cancel the request" in app.agent.working()
        run("agent_cancel")
        _wait(lambda: app.agent.working() is None)
    finally:
        app.win.set_control_scheme(controls.VIM)


# ── Going wrong ──

def test_a_failed_start_is_said_and_what_waited_is_not_sent(app, installed,
                                                            monkeypatch):
    monkeypatch.setenv("ACP_START", "login")
    agentline.save_agent("gemini")
    app.colon("add a cache")
    _wait(lambda: app.agent.starting is None)
    assert app.toast() == ("Gemini CLI needs a login: run gemini once in a "
                           "terminal and sign in, or set GEMINI_API_KEY · "
                           "nothing was sent")
    assert app.agent.chip.text() == "✦ no agent connected"
    # Not tried again until it is picked again.
    app.colon()
    assert app.agent.starting is None
    _esc(app)


def test_an_agent_that_stops_halfway_is_said_and_can_be_picked_again(app):
    _pick(app)
    app.agent.ask("die")
    _wait(lambda: app.agent.running is None, what="the end")
    assert app.toast().startswith("Gemini CLI stopped (exit code 3): the "
                                  "model went away, before it finished")
    _wait(lambda: app.agent.chip.text() == "✦ Gemini CLI · gone")
    assert app.agent.working() is None
    _pick(app)
    assert app.agent.chip.text() == "✦ Gemini CLI"


def test_stop_hosting_ends_the_agent(app, installed):
    _pick(app)
    app.agent.stop()
    assert not any(map(alive, installed.pids()))
    assert app.agent.running is None
