"""The agent the desktop app starts itself (``grafli.serve.launch``), on the
app's host without a window: an installed agent is found and started over the
Agent Client Protocol, its edits come back through grafli's own tools, what
it asks waits for the user, a cancelled request changes nothing more, a start
that fails says why, and no process stays behind. The agent is
``tests/acp_agent.py``, a process of its own that starts the bridge as the
real ones do."""

from __future__ import annotations

import json
import os
import queue
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytest.importorskip("starlette")
pytest.importorskip("uvicorn")
pytest.importorskip("websockets.sync.client")
pytest.importorskip("acp")

from grafli.serve import launch  # noqa: E402
from grafli.serve.host import Host  # noqa: E402
from tests.test_serve import BOARD  # noqa: E402
from tests.test_serve_agent import Session  # noqa: E402
from tests.test_serve_presence import Peer  # noqa: E402

SCRIPT = Path(__file__).with_name("acp_agent.py")
REPO = SCRIPT.parent.parent
posix = pytest.mark.skipif(os.name != "posix", reason="process groups")


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def wait(pred, what="it", timeout=15.0):
    deadline = time.monotonic() + timeout
    while not pred():
        assert time.monotonic() < deadline, f"{what} did not happen"
        time.sleep(0.02)


class Installed:
    """A PATH with the scripted agent on it under the real agents' names."""

    def __init__(self, tmp_path: Path, monkeypatch):
        self.bin = tmp_path / "bin"
        self.bin.mkdir()
        self.log = tmp_path / "agent.log"
        self.log.touch()
        monkeypatch.setattr(launch, "_EXTRA_PATH", ())
        monkeypatch.setenv("PATH", f"{self.bin}{os.pathsep}/usr/bin"
                                   f"{os.pathsep}/bin")
        monkeypatch.setenv("ACP_LOG", str(self.log))
        monkeypatch.setenv("PYTHONPATH", str(REPO))
        self.install("gemini")
        self.install("claude-agent-acp")

    def install(self, name: str):
        exe = self.bin / name
        exe.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{SCRIPT}" "$@"\n')
        exe.chmod(0o755)

    def saw(self, event: str) -> list[dict]:
        return [m for m in map(json.loads, self.log.read_text().splitlines())
                if m["event"] == event]

    def pids(self) -> list[int]:
        return [m["pid"] for e in ("start", "tools") for m in self.saw(e)]


@pytest.fixture
def installed(tmp_path, monkeypatch):
    return Installed(tmp_path, monkeypatch)


class Desk:
    """The app's host and what it is told, without the app."""

    def __init__(self, root: Path):
        root.mkdir()
        self.path = root / "b.grafli"
        self.path.write_text(BOARD, encoding="utf-8")
        self.heard: list[dict] = []
        self.news: queue.Queue = queue.Queue()
        self.host = Host(root, self._hear, port=0)
        self.host.start()
        assert self.host.present(self.path).result(20) == "b"

    def _hear(self, msg):
        self.heard.append(msg)
        self.news.put(msg)

    def until(self, kind: str, pred=lambda m: True, timeout=20) -> dict:
        deadline = time.monotonic() + timeout
        while True:
            msg = self.news.get(timeout=max(deadline - time.monotonic(), .01))
            if msg.get("t") == kind and pred(msg):
                return msg

    def start(self, kind="gemini") -> dict:
        return self.host.start_agent(kind).result(30)

    def ask(self, text, about=None) -> dict:
        return self.host.ask(text, about).result(10)

    def text(self) -> str:
        return self.path.read_text(encoding="utf-8")


@pytest.fixture
def desk(tmp_path):
    d = Desk(tmp_path / "boards")
    yield d
    d.host.stop()


# ── What is installed, and how each agent is held to the board ──

def test_an_agent_that_is_not_installed_is_named_with_what_is_missing(
        installed, desk):
    (installed.bin / "gemini").unlink()
    assert launch.find(launch.kind("gemini")) is None
    assert launch.find(launch.kind("claude")) is not None
    got = desk.start("gemini")
    assert got == {"t": "error", "message": "Gemini CLI is not installed: "
                   "npm install -g @google/gemini-cli"}


def test_an_agent_is_started_in_an_empty_folder_with_its_rules(
        installed, desk, monkeypatch):
    monkeypatch.setenv("CLAUDECODE", "1")
    assert desk.start("gemini") == {"t": "ack", "agent": "Gemini CLI"}
    seen = installed.saw("start")[0]
    assert seen["argv"][0] == "--acp" and "--skip-trust" in seen["argv"]
    assert seen["files"] == [] and seen["cwd"] != str(desk.path.parent)
    assert seen["claudecode"] is None
    # Denied unless named; reading is asked; only grafli's tools are allowed.
    import tomllib
    rules = sorted(tomllib.loads(seen["policy"])["rule"],
                   key=lambda r: r["priority"])
    assert [r["decision"] for r in rules] == ["deny", "ask_user", "allow"]
    assert rules[0]["toolName"] == "*"
    # Named one by one: Gemini CLI matches no rule by the server's name.
    offered = installed.saw("tools")[0]["names"]
    assert rules[2]["toolName"] == [f"mcp_grafli_{t}" for t in offered]
    # The mode it came up in decides by itself what it runs: changed.
    assert installed.saw("session/set_mode")[0]["params"]["modeId"] == "default"
    tools = installed.saw("tools")[0]
    assert "connect" not in tools["names"] and "read_board" in tools["names"]
    assert tools["capabilities"] == {"tools": {}}


def test_claude_is_started_without_the_users_settings_and_plan_login(
        installed, desk):
    installed.install("claude")
    assert desk.start("claude")["agent"] == "Claude"
    seen = installed.saw("start")[0]
    assert seen["argv"] == ["--hide-claude-auth"]
    assert seen["executable"] == str(installed.bin / "claude")
    options = installed.saw("session/new")[0]["params"]["_meta"][
        "claudeCode"]["options"]
    assert options["settingSources"] == []
    assert options["allowedTools"] == ["mcp__grafli"]
    assert options["settings"]["permissions"]["ask"] == options["tools"]
    assert not {"Bash", "Write", "Edit"} & set(options["tools"])


def test_a_plan_login_is_one_constant(monkeypatch, tmp_path):
    k = launch.kind("claude")
    assert launch.CLAUDE_PLAN_LOGIN is False
    assert k.args(tmp_path) == ["--hide-claude-auth"]
    monkeypatch.setattr(launch, "CLAUDE_PLAN_LOGIN", True)
    assert k.args(tmp_path) == []


# ── A request, and whose ──

def test_a_request_comes_back_as_an_edit_and_is_open_until_the_turn_ends(
        installed, desk, monkeypatch):
    monkeypatch.setenv("ACP_AFTER_WRITE", "0.6")
    desk.start()
    assert desk.ask("add a cache between api and db", "a") == {
        "t": "ack", "id": None, "agent": "Gemini CLI"}
    work = desk.until("work", lambda m: m["work"])["work"]
    assert work["by"] == "Gemini CLI"
    mark = desk.until("marked")
    assert mark["by"] == "Gemini CLI" and mark["ids"] == ["cache"]
    written = time.monotonic()
    turn = desk.until("turn")
    assert time.monotonic() - written > 0.3
    assert turn["edits"] == 1 and not turn["cancelled"]
    assert '"Cache"' in desk.text()
    works = [m["work"] for m in desk.heard if m["t"] == "work"]
    assert works[-1] is None
    prompt = installed.saw("session/prompt")[0]["params"]["prompt"][0]["text"]
    assert 'about its element a ("A")' in prompt and "write_board" in prompt
    # The edit is taken back as any agent's.
    assert desk.host.undo_agent().result(10)["t"] == "ack"
    assert '"Cache"' not in desk.text()
    # What the user did is told with the next request, not as one.
    desk.ask("what is on the board?")
    said = desk.until("turn")
    assert said["text"] == "Let me see. Two boxes, one arrow."
    assert said["edits"] == 0
    second = installed.saw("session/prompt")[1]["params"]["prompt"][0]["text"]
    assert "undid your last edit" in second and "authoring_guide" not in second


def _seat(tab):
    """The agent as *tab* was last told of it."""
    return [m for m in tab.seen if m["t"] == "peers"][-1]["agent"]


def test_a_browser_tab_is_answered_as_if_no_agent_were_connected(
        installed, desk):
    class Where:
        def url(self, name):
            return f"ws://127.0.0.1:{desk.host.port}/ws/{name}"
    desk.start()
    # An author of the tab's own choosing does not make it the app.
    for key in (desk.host.keys.editor, desk.host.keys.presenter):
        tab = Peer(Where(), "b", key, name="Anna", author="app")
        assert _seat(tab) is None
        got = tab.send({"t": "ask", "text": "add a cache"})
        assert got["t"] == "error"
        assert got["message"].startswith("no agent is connected, so nothing")
        tab.close()
    assert not installed.saw("session/prompt")
    # A session connected by hand serves the tabs as before, in its place.
    session = Session(Path(os.environ["GRAFLI_STATE_DIR"]))
    assert not session.tool("connect", name="Mine").get("isError")
    gone = desk.until("launch")
    assert gone["why"] == "Mine took over, so Gemini CLI was stopped"
    tab = Peer(Where(), "b", desk.host.keys.editor, name="Anna")
    assert _seat(tab)["name"] == "Mine"
    assert tab.send({"t": "ask", "text": "add a cache"})["agent"] == "Mine"
    assert session.note()["params"]["content"] == "add a cache"
    tab.close()
    session.kill()
    wait(lambda: not any(map(alive, installed.pids())), "the agent ending")


def test_a_bridge_naming_a_run_that_is_not_there_gets_nothing(desk):
    from websockets.sync.client import connect
    with connect(f"ws://127.0.0.1:{desk.host.port}/agent") as ws:
        ws.send(json.dumps({"t": "hello", "key": desk.host.keys.agent,
                            "run": "made-up"}))
        with pytest.raises(Exception) as e:
            ws.recv(timeout=5)
    assert "4401" in str(e.value)
    assert desk.host.agent() is None


# ── What it asks ──

@pytest.mark.parametrize("allow, chosen", [(True, "once"), (False, "no")])
def test_what_the_agent_asks_waits_for_the_users_answer(installed, desk,
                                                        allow, chosen):
    desk.start()
    desk.ask("read the notes")
    q = desk.until("question")["question"]
    assert q["by"] == "Gemini CLI" and q["title"] == "read: notes.txt"
    assert "/etc/notes.txt" in q["detail"]
    time.sleep(0.3)
    assert not installed.saw("answer")
    # Only the question shown is answered.
    assert desk.host.answer(q["id"] + 1, True).result(5)["t"] == "error"
    assert not installed.saw("answer")
    assert desk.host.answer(q["id"], allow).result(5)["t"] == "ack"
    assert desk.until("turn")["text"] == f"answer: {chosen}"
    assert desk.host.answer(q["id"], True).result(5)["t"] == "error"


def test_an_agent_that_does_not_ask_first_is_stopped(installed, desk):
    desk.start()
    desk.ask("peek without asking")
    assert desk.until("launch")["why"] == (
        "Gemini CLI did not ask before it used a tool (read: /etc/passwd), "
        "so it was stopped")
    wait(lambda: not any(map(alive, installed.pids())), "the agent ending")


def test_a_standing_permission_is_never_given(installed, desk):
    desk.start()
    desk.ask("allow this only for good")
    assert desk.until("turn")["text"] == "answer: no"
    assert not [m for m in desk.heard if m["t"] == "question"]


def test_the_question_shows_what_hides_and_what_was_cut():
    title, detail = launch.describe({
        "kind": "execute", "title": "ls \u202egnp.x\x1b[2K",
        "rawInput": {"command": "x" * launch.DETAIL_MAX_CHARS}})
    assert title == "run: ls \\u202egnp.x\\u001b[2K"
    assert "\u202e" not in detail and "\x1b" not in detail
    assert "are not shown" in detail.splitlines()[0]


# ── Cancelling ──

def test_a_cancelled_request_changes_nothing_more(installed, desk):
    desk.start()
    assert desk.host.cancel().result(5)["t"] == "error"
    desk.ask("wait then write")
    wait(lambda: installed.saw("session/prompt"))
    assert desk.host.cancel().result(5)["t"] == "ack"
    turn = desk.until("turn")
    assert turn["cancelled"] and turn["edits"] == 0
    assert desk.text() == BOARD
    assert "the user cancelled" in installed.saw("wrote")[0]["got"][0]
    # The next request is worked on as usual.
    desk.ask("add a cache")
    assert desk.until("turn")["edits"] == 1


def test_cancelling_takes_the_open_question_back(installed, desk):
    desk.start()
    desk.ask("ask and wait")
    q = desk.until("question")["question"]
    desk.host.cancel().result(5)
    assert desk.until("question")["question"] is None
    assert desk.until("turn")["cancelled"]
    assert installed.saw("answer")[0]["outcome"] == {"outcome": "cancelled"}
    assert desk.host.answer(q["id"], True).result(5)["t"] == "error"


def test_an_agent_that_ignores_the_cancel_is_ended(installed, desk,
                                                   monkeypatch):
    monkeypatch.setattr(launch, "CANCEL_TIMEOUT_S", 0.3)
    desk.start()
    desk.ask("ignore cancel")
    wait(lambda: installed.saw("session/prompt"))
    desk.host.cancel().result(5)
    assert "did not cancel" in desk.until("launch")["why"]
    wait(lambda: not any(map(alive, installed.pids())), "the agent ending")


# ── Going wrong ──

@pytest.mark.parametrize("start, says", [
    ("login", "Gemini CLI needs a login: run gemini once in a terminal"),
    ("die", "Gemini CLI stopped (exit code 7): no such model"),
    ("version", "speaks version 9 of the Agent Client Protocol"),
    ("nomode", "Gemini CLI refused: no such mode"),
    ("silent", "Gemini CLI did not answer within 2 s"),
])
def test_a_start_that_fails_says_why_and_leaves_no_process(
        installed, desk, monkeypatch, start, says):
    monkeypatch.setattr(launch, "START_TIMEOUT_S", 2)
    monkeypatch.setenv("ACP_START", start)
    got = desk.start()
    assert got["t"] == "error" and says in got["message"], got
    assert desk.host.agent() is None
    assert installed.pids() and not any(map(alive, installed.pids()))


def test_a_claude_plan_login_is_refused_with_the_way_in(installed, desk,
                                                        monkeypatch):
    monkeypatch.setenv("ACP_START", "plan")
    got = desk.start("claude")
    assert got["message"].startswith("grafli cannot start Claude with a "
                                     "claude.ai plan login; set ANTHROPIC_")


def test_an_agent_that_stops_halfway_is_reported_and_gone(installed, desk):
    desk.start()
    desk.ask("die")
    gone = desk.until("launch")
    assert gone["why"] == ("Gemini CLI stopped (exit code 3): the model went "
                           "away, before it finished the request")
    assert desk.host.agent()["present"] is False
    assert [m["work"] for m in desk.heard if m["t"] == "work"][-1] is None
    wait(lambda: not any(map(alive, installed.pids())), "the bridge ending")
    # Another one can be started at once.
    assert desk.start("claude")["t"] == "ack"


# ── No process stays behind ──

@posix
def test_stopping_ends_an_agent_that_does_not_want_to(installed, desk,
                                                      monkeypatch):
    monkeypatch.setenv("ACP_LINGER", "1")
    desk.start()
    pids = installed.pids()
    assert len(pids) == 2 and all(map(alive, pids))
    desk.host.stop()
    wait(lambda: not any(map(alive, pids)), "the agent ending", 5)


@posix
def test_the_agent_ends_with_an_app_that_is_killed(installed, tmp_path,
                                                   monkeypatch):
    monkeypatch.setenv("ACP_LINGER", "1")
    root = tmp_path / "boards"
    root.mkdir()
    (root / "b.grafli").write_text(BOARD, encoding="utf-8")
    app = subprocess.Popen([sys.executable, "-c", (
        "import sys, time\nfrom pathlib import Path\n"
        "from grafli.serve.host import Host\n"
        "h = Host(Path(sys.argv[1]), lambda m: None, port=0)\n"
        "h.start()\nprint(h.start_agent('gemini').result(30), flush=True)\n"
        "time.sleep(60)\n"), str(root)], stdout=subprocess.PIPE, text=True,
        cwd=REPO)
    try:
        assert "'ack'" in app.stdout.readline()
        pids = installed.pids()
        assert len(pids) == 2 and all(map(alive, pids))
    finally:
        app.send_signal(signal.SIGKILL)
        app.wait(10)
    wait(lambda: not any(map(alive, pids)), "the agent ending", 8)
