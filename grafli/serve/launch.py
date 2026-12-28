"""The agent the desktop app starts itself, over the Agent Client Protocol.

``grafli agent`` waits for a session the presenter already runs. This module
is the other way: the app starts an installed agent (``AGENTS``) as a child
process, speaks ACP (https://agentclientprotocol.com) with it on stdin and
stdout, and sends it what is typed or asked in the app as prompts. The agent
works the board through the same ``grafli agent`` tools, which the app hands
it as an MCP server, so its edits, proposals and their undo are the ones of
a connected session.

* ``Launched`` holds the agent's seat itself: its ``conn`` is the
  ``AgentConn`` the hub knows. The bridge the agent starts names the run
  (``agents.RUN_ENV``) and acts for that seat instead of taking it.
* A request is open until the agent's turn ends, not until its first write.
* What the agent may do is fixed when it starts, per agent, in ``AGENTS``:
  grafli's board tools run unasked, reading files and the web is asked, and
  nothing else is offered. Whatever the agent asks reaches the app as a
  question; nothing here answers one with yes.
* It runs in an empty folder of grafli's own. A board's folder can come from
  anywhere, and agents read settings and hooks from the folder they run in.
* ``leash`` ends the agent and its children with the app, also when the app
  is killed.

Everything runs on the host's asyncio loop. What the app shows is passed to
*tell* as messages, beside the ones a tab gets: ``{"t": "launch", "state",
"name", "why"}``, ``{"t": "question", "question"}`` and ``{"t": "turn",
...}``. No Qt.
"""

from __future__ import annotations

import asyncio
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from grafli.serve import agent as agents

PROTOCOL_VERSION = 1
START_TIMEOUT_S = 60
# How long a cancelled turn may take to end before the agent is ended.
CANCEL_TIMEOUT_S = 10
# How long the agent may take to end by itself once its stdin is closed.
EXIT_TIMEOUT_S = 0.5
KILL_TIMEOUT_S = 6
# One message may hold a rendered board.
LINE_LIMIT = 64 * 1024 * 1024
# The longest question shown; what is cut is said.
DETAIL_MAX_CHARS = 20000

AUTH_REQUIRED = -32000

# May Claude be started with a claude.ai plan login (Pro, Max, Team)?
# Anthropic does not let third-party apps offer that login unless approved,
# so it is off: the adapter then takes an API key or a Console login only.
CLAUDE_PLAN_LOGIN = False

# Where installers put commands that an app not started from a terminal does
# not have on its PATH.
_EXTRA_PATH = ("~/.local/bin", "/opt/homebrew/bin", "/usr/local/bin",
               "~/.npm-global/bin")
# What a Claude Code session sets for its own children: an agent started
# from the app is not one of them, even when the app's terminal is.
_NOT_PASSED_ON = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT",
                  "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_CHILD_SESSION",
                  "CLAUDE_CODE_MESSAGING_SOCKET",
                  "CLAUDE_CODE_MESSAGING_TOKEN")

# The tools an agent works the board with: all of the bridge's but those a
# session connects with.
BOARD_TOOLS = ("read_board", "write_board", "undo_board", "render_board",
               "authoring_guide")

# Gemini CLI's rules for this run, as an admin policy: they outrank the
# user's own and hold in every approval mode; the highest priority wins. The
# board's tools are named one by one: a rule with mcpName = "grafli" matches
# none of them in Gemini CLI 0.74, which looks for the server "mcp_grafli".
GEMINI_POLICY = f"""\
[[rule]]
toolName = "*"
decision = "deny"
priority = 100

[[rule]]
toolName = ["read_file", "list_directory", "glob", "grep_search",
            "web_fetch", "google_web_search"]
decision = "ask_user"
priority = 200

[[rule]]
toolName = {json.dumps([f"mcp_{agents.MCP_NAME}_{t}" for t in BOARD_TOOLS])}
decision = "allow"
priority = 300
"""

CLAUDE_TOOLS = ("Read", "Glob", "Grep", "WebFetch", "WebSearch")

# What a tool call can do beyond the board: never without a question first.
ASKED_KINDS = frozenset(("read", "search", "fetch", "execute", "edit",
                         "delete", "move"))

PREFACE = """\
You are the agent of a live grafli board, open in the grafli desktop app in \
front of the user. Requests come from there, one per message. Answer each \
one on the board: read it with read_board, change it with write_board (the \
whole text, against the version you read), and look at it with render_board \
when the layout matters. Before your first write_board, read authoring_guide. \
Only grafli's tools run without the user being asked; use another one only \
when the request needs it. When a request needs no change of the board, \
answer in a few plain sentences.
"""


class StartError(Exception):
    """The agent did not start; the message says why, for the user."""


@dataclass(frozen=True)
class Kind:
    """An agent the app can start."""
    id: str
    title: str
    command: str
    install: str
    login: str
    # The mode whose rules ask before a tool runs; the run fails without it.
    mode: str
    args: Callable[[Path], list[str]]
    env: Callable[[], dict[str, str]] = dict
    meta: Callable[[], dict] = dict

    def missing(self) -> str:
        return f"{self.title} is not installed: {self.install}"


def _gemini_args(private: Path) -> list[str]:
    policy = private / "policy.toml"
    policy.write_text(GEMINI_POLICY, encoding="utf-8")
    # --skip-trust: Gemini leaves out every MCP server in a folder it does
    # not trust; the folder is grafli's own and empty.
    return ["--acp", "--admin-policy", str(policy), "--skip-trust",
            "--allowed-mcp-server-names", agents.MCP_NAME]


def _claude_args(_private: Path) -> list[str]:
    return [] if CLAUDE_PLAN_LOGIN else ["--hide-claude-auth"]


def _claude_env() -> dict[str, str]:
    """The user's own Claude Code, unless they named another: the adapter
    brings a copy, which is not the one the user updates."""
    own = shutil.which("claude", path=search_path())
    if own and not os.environ.get("CLAUDE_CODE_EXECUTABLE"):
        return {"CLAUDE_CODE_EXECUTABLE": own}
    return {}


def _claude_meta() -> dict:
    # settingSources: none of the user's or a folder's settings, whose allow
    # rules, hooks and default mode would decide in the user's place.
    return {"claudeCode": {"options": {
        "settingSources": [], "strictMcpConfig": True,
        "tools": list(CLAUDE_TOOLS),
        "allowedTools": [f"mcp__{agents.MCP_NAME}"],
        "allowDangerouslySkipPermissions": False,
        "settings": {"permissions": {"defaultMode": "default",
                                     "ask": list(CLAUDE_TOOLS)}}}}}


AGENTS = (
    Kind("gemini", "Gemini CLI", "gemini",
         "npm install -g @google/gemini-cli",
         "run gemini once in a terminal and sign in, or set GEMINI_API_KEY",
         "default", _gemini_args),
    # "Claude": Anthropic's rules keep the name Claude Code to its product.
    Kind("claude", "Claude", "claude-agent-acp",
         "npm install -g @agentclientprotocol/claude-agent-acp",
         "set ANTHROPIC_API_KEY, or run claude auth login --console in a "
         "terminal", "default", _claude_args, _claude_env, _claude_meta),
)


def kind(kind_id: str) -> Kind | None:
    return next((k for k in AGENTS if k.id == kind_id), None)


def search_path() -> str:
    have = os.environ.get("PATH", os.defpath).split(os.pathsep)
    more = [str(Path(p).expanduser()) for p in _EXTRA_PATH]
    return os.pathsep.join(have + [p for p in more if p not in have])


def find(k: Kind) -> str | None:
    """Where *k* is installed, or None."""
    return shutil.which(k.command, path=search_path())


def missing_package() -> str | None:
    """What starting an agent needs and is not installed, as a sentence."""
    try:
        import acp  # noqa: F401
    except ImportError:
        return ("starting an agent needs grafli's serve extra (missing: "
                "agent-client-protocol); install it with "
                "pip install 'grafli[serve]'")
    return None


def visible(text: str) -> str:
    """*text* with every character that hides or reorders others spelled
    out, so what the user is asked is what they read."""
    return "".join(
        c if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf")
        else f"\\u{ord(c):04x}" for c in text.replace("\r\n", "\n"))


def _block_text(block: dict) -> str:
    if block.get("type") == "diff":
        old, new = block.get("oldText") or "", block.get("newText") or ""
        return f"{block.get('path', '')}\n- {old}\n+ {new}"
    inner = block.get("content")
    return str(inner.get("text") or "") if isinstance(inner, dict) else ""


def describe(call: dict) -> tuple[str, str]:
    """What an agent wants to do, from its tool call: one line, and all it
    said about it."""
    kind_word = {"read": "read", "search": "search", "fetch": "fetch",
                 "edit": "edit", "delete": "delete", "move": "move",
                 "execute": "run"}.get(call.get("kind") or "", "use")
    title = visible(str(call.get("title") or call.get("name") or "a tool"))
    parts = [title]
    parts += [str(at.get("path")) for at in call.get("locations") or ()
              if at.get("path") and str(at["path"]) not in title]
    given = call.get("rawInput")
    # Left out only when the title already says every value of it.
    if given and not (isinstance(given, dict) and all(
            isinstance(v, str) and v in title for v in given.values())):
        parts.append(json.dumps(given, ensure_ascii=False, indent=1))
    parts += [_block_text(b) for b in call.get("content") or ()]
    detail = visible("\n".join(dict.fromkeys(p for p in parts if p)))
    if len(detail) > DETAIL_MAX_CHARS:
        cut = len(detail) - DETAIL_MAX_CHARS
        detail = (f"{cut} characters at the end are not shown.\n\n"
                  + detail[:DETAIL_MAX_CHARS])
    return f"{kind_word}: {title.splitlines()[0] if title else ''}", detail


@dataclass
class Question:
    """What the agent asked and waits for: allowed only by the user."""
    id: int
    title: str
    detail: str
    answer: asyncio.Future = field(repr=False)


class Launched:
    """One agent the app started: its process, its ACP session, its seat."""

    def __init__(self, k: Kind, port: int, tell: Callable[[dict], None],
                 only_for: Callable[[object], bool] | None = None,
                 unseat: Callable | None = None, answered: Callable | None = None,
                 doing: Callable | None = None,
                 log: Callable[[str], None] | None = None,
                 state_where: Path | None = None):
        self.kind = k
        self.port = port
        self.token = secrets.token_urlsafe(24)
        self.conn = agents.AgentConn(
            self._receive, self._replaced, k.title, run=self.token,
            only_for=only_for, refuses=self._refuses, wrote=self._wrote)
        self._tell = tell
        self._unseat, self._answered, self._doing = unseat, answered, doing
        self._log = log or (lambda _m: None)
        self._where = state_where
        self._proc: asyncio.subprocess.Process | None = None
        self._held: int | None = None
        self._private: Path | None = None
        self._own_folder: Path | None = None
        self._acp = None
        self._session = ""
        self._errors: deque[str] = deque(maxlen=20)
        self._tasks: list[asyncio.Task] = []
        self._requests: asyncio.Queue = asyncio.Queue()
        self._notices: list[str] = []
        self._turns = 0
        # The request worked on now, and whether the user cancelled it.
        self._current: dict | None = None
        self._cancelled = False
        # A request failed with the agent: ``_work`` says so, not ``_watch``.
        self._failing = False
        self._said: list[str] = []
        self._edits = 0
        self._calls: dict[str, dict] = {}
        self._questions: list[Question] = []
        self._next_question = 1
        self._stopping: asyncio.Task | None = None
        # Who took the seat, once another session did.
        self._by = "another session"

    # ── Starting ──

    async def start(self) -> None:
        """Start the agent and open its session; raises ``StartError``."""
        why = missing_package()
        if why:
            raise StartError(why)
        path = find(self.kind)
        if path is None:
            raise StartError(self.kind.missing())
        try:
            await self._spawn(path)
            await asyncio.wait_for(self._open(), START_TIMEOUT_S)
        except asyncio.CancelledError:
            await self._end()
            raise
        except Exception as e:
            stopped = self._stopping is not None
            why = await self._why(e)
            await self._end()
            raise StartError("stopped" if stopped else why) from e
        self._tasks.append(asyncio.create_task(self._work()))
        self._tasks.append(asyncio.create_task(self._watch()))

    async def _spawn(self, path: str) -> None:
        self._private = Path(tempfile.mkdtemp(prefix="grafli-agent-"))
        env = {k: v for k, v in os.environ.items() if k not in _NOT_PASSED_ON}
        env["PATH"] = search_path()
        env.update(self.kind.env())
        command = [path, *self.kind.args(self._private)]
        extra: dict = {}
        read = None
        if os.name == "posix":
            read, self._held = os.pipe()
            command = [sys.executable, "-I",
                       str(Path(__file__).with_name("leash.py")), str(read),
                       *command]
            extra = {"pass_fds": (read,), "start_new_session": True}
        try:
            self._proc = await asyncio.create_subprocess_exec(
                *command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, env=env, cwd=str(self._folder()),
                limit=LINE_LIMIT, **extra)
        finally:
            if read is not None:
                os.close(read)
        self._tasks.append(asyncio.create_task(self._read_errors()))
        self._log(f"agent: started {self.kind.title} (pid {self._proc.pid})")

    def _folder(self) -> Path:
        """The empty folder the agent runs in: always the same one, so an
        agent that remembers its folders remembers one of grafli's."""
        folder = (self._where or agents.state_dir()) / "agent-folder"
        folder.mkdir(parents=True, exist_ok=True)
        if any(folder.iterdir()):
            folder = self._private / "folder"
            folder.mkdir()
        return folder

    async def _read_errors(self) -> None:
        left = b""
        while chunk := await self._proc.stderr.read(4096):
            *lines, left = (left + chunk).split(b"\n")
            left = left[-4096:]
            for line in lines:
                text = line.decode("utf-8", "replace").strip()
                if text:
                    self._errors.append(text[:500])
        if left.strip():
            self._errors.append(left.decode("utf-8", "replace").strip()[:500])

    async def _open(self) -> None:
        import acp
        from acp import schema
        from grafli import __version__
        self._acp = acp.connect_to_agent(_client(self), self._proc.stdin,
                                         self._proc.stdout)
        hello = await self._acp.initialize(
            protocol_version=PROTOCOL_VERSION,
            client_capabilities=schema.ClientCapabilities(),
            client_info=schema.Implementation(name="grafli",
                                              version=__version__))
        if hello.protocol_version != PROTOCOL_VERSION:
            raise StartError(
                f"{self.kind.title} speaks version {hello.protocol_version} "
                f"of the Agent Client Protocol, grafli version "
                f"{PROTOCOL_VERSION}")
        env = {agents.RUN_ENV: self.token}
        for name in ("GRAFLI_STATE_DIR", "XDG_STATE_HOME", "PYTHONPATH"):
            if os.environ.get(name):
                env[name] = os.environ[name]
        if self._where is not None:
            env["GRAFLI_STATE_DIR"] = str(self._where)
        tools = schema.McpServerStdio(
            name=agents.MCP_NAME, command=sys.executable,
            # -P: the folder the agent runs in is no place to import from.
            args=["-P", "-m", "grafli.serve.mcp", "--port", str(self.port)],
            env=[schema.EnvVariable(name=k, value=v) for k, v in env.items()])
        session = await self._acp.new_session(
            cwd=str(self._folder()), mcp_servers=[tools], **self.kind.meta())
        self._session = session.session_id
        modes = session.modes
        if modes is None or modes.current_mode_id != self.kind.mode:
            # Fails the start when it cannot be set: in another mode the
            # agent may decide by itself what it runs.
            await self._acp.set_session_mode(session_id=self._session,
                                             mode_id=self.kind.mode)

    async def _why(self, e: BaseException) -> str:
        """Why the agent did not start or stopped, for the user."""
        title = self.kind.title
        if isinstance(e, StartError):
            return str(e)
        if isinstance(e, TimeoutError):
            return f"{title} did not answer within {START_TIMEOUT_S} s"
        code = getattr(e, "code", None)
        if code == AUTH_REQUIRED:
            return self._login(getattr(e, "data", None))
        if code is not None:
            return f"{title} refused: {visible(str(e))[:300]}"
        # The connection closed: the process is ending or gone.
        try:
            await asyncio.wait_for(self._proc.wait(), 2)
            await asyncio.sleep(0.05)
        except (TimeoutError, AttributeError):
            return f"{title} closed the connection"
        last = f": {visible(self._errors[-1])[:300]}" if self._errors else ""
        return f"{title} stopped (exit code {self._proc.returncode}){last}"

    def _login(self, data) -> str:
        reason = data.get("reason") if isinstance(data, dict) else None
        if reason == "claude_subscription_not_supported":
            return (f"grafli cannot start {self.kind.title} with a claude.ai "
                    f"plan login; {self.kind.login}")
        return f"{self.kind.title} needs a login: {self.kind.login}"

    # ── Requests, one turn each ──

    async def _receive(self, msg: dict) -> None:
        """What the hub pushes to the seat."""
        if msg.get("t") == "request":
            self._requests.put_nowait(msg)
        elif msg.get("t") == "notice":
            # No turn of its own: the agent hears it with the next request.
            self._notices.append(str(msg.get("text") or ""))
        elif msg.get("t") == "replaced":
            self._by = str(msg.get("by") or self._by)

    async def _replaced(self) -> None:
        """Another session took the seat."""
        self.stop_soon(f"{self._by} took over, so {self.kind.title} was "
                       "stopped")

    def _refuses(self) -> str | None:
        """Why the agent may not change the board now, or None."""
        if self._current is None:
            return "no request is open; change the board only on a request"
        if self._cancelled:
            return "the user cancelled this request; change nothing more"
        return None

    def _wrote(self) -> None:
        self._edits += 1

    def _prompt(self, msg: dict) -> str:
        about = msg.get("about")
        where = f"Request on the board \"{msg.get('board')}\""
        if isinstance(about, dict):
            where += (f", about its element {about.get('id')} "
                      f"({json.dumps(about.get('label') or '', ensure_ascii=False)})")
        parts = [] if self._turns else [PREFACE]
        if self._notices:
            parts.append("Since your last answer: " + " ".join(self._notices))
            self._notices.clear()
        parts.append(f"{where}:\n{msg.get('text')}")
        return "\n".join(parts)

    async def _work(self) -> None:
        while True:
            msg = await self._requests.get()
            self._current, self._cancelled = msg, False
            self._said, self._edits = [], 0
            self._calls.clear()
            problem = stop = None
            try:
                stop = await self._turn(self._prompt(msg))
            except asyncio.CancelledError:
                raise
            except Exception as e:
                problem = e
            self._turns += 1
            cancelled = self._cancelled
            self._failing = problem is not None and getattr(
                problem, "code", None) in (None, AUTH_REQUIRED)
            self._current = None
            self._drop_questions()
            if self._failing:
                # Its process or its login is gone: nothing more can be asked.
                self.stop_soon(await self._halfway(problem))
                return
            if self._answered is not None:
                await self._answered()
            self._tell({"t": "turn", "by": self.kind.title,
                        "text": visible("".join(self._said)).strip(),
                        "edits": self._edits, "cancelled": cancelled,
                        "stop": stop,
                        "why": None if problem is None
                        else await self._why(problem)})

    async def _halfway(self, e: Exception) -> str:
        why = await self._why(e)
        if getattr(e, "code", None) == AUTH_REQUIRED:
            return why
        return f"{why}, before it finished the request"

    async def _turn(self, text: str) -> str:
        from acp import schema
        got = await self._acp.prompt(
            session_id=self._session,
            prompt=[schema.TextContentBlock(type="text", text=text)])
        return got.stop_reason

    async def cancel(self) -> bool:
        """Cancel the request worked on now; False when there is none."""
        turn = self._current
        if turn is None:
            return False
        if self._cancelled:
            return True
        self._cancelled = True
        self._drop_questions()
        self._tasks = [t for t in self._tasks if not t.done()]
        self._tasks.append(asyncio.create_task(self._insist(turn)))
        try:
            await self._acp.cancel(session_id=self._session)
        except Exception:
            pass  # its process is gone, which ends the turn
        return True

    async def _insist(self, turn: dict) -> None:
        await asyncio.sleep(CANCEL_TIMEOUT_S)
        if self._current is turn:
            self.stop_soon(f"{self.kind.title} did not cancel within "
                           f"{CANCEL_TIMEOUT_S} s, so it was stopped")

    # ── What the agent says and asks ──

    def heard(self, update: dict) -> None:
        what = update.get("sessionUpdate")
        if what == "agent_message_chunk":
            self._said.append(str((update.get("content") or {}).get("text")
                                  or ""))
        elif what in ("tool_call", "tool_call_update"):
            # What it says after its last tool is its answer.
            if what == "tool_call":
                self._said = []
            call = self._calls.setdefault(str(update.get("toolCallId")), {})
            call.update({k: v for k, v in update.items() if v})
            self._check(call)

    def _check(self, call: dict) -> None:
        """End an agent that used a tool it had to ask about. The rules it
        was started with prevent that; an agent may drop rules it cannot
        read without saying so, as Gemini CLI does."""
        if (call.get("status") in ("in_progress", "completed")
                and call.get("kind") in ASKED_KINDS and not call.get("asked")
                and not str(call.get("name") or "").startswith(
                    f"mcp__{agents.MCP_NAME}__")):
            self.stop_soon(f"{self.kind.title} did not ask before it used a "
                           f"tool ({describe(call)[0]}), so it was stopped")

    async def ask(self, call: dict, options: list[dict]) -> str | None:
        """Ask the user about *call*; the option they chose, or None when
        the request was cancelled."""
        if self._current is None or self._cancelled:
            return None
        once = {o["kind"]: o["optionId"] for o in reversed(options)}
        refuse = once.get("reject_once")
        if "allow_once" not in once:
            # Only a standing permission is offered: not something to give
            # from a question about one step.
            return refuse
        known = self._calls.setdefault(str(call.get("toolCallId")), {})
        known["asked"] = True
        title, detail = describe({**known, **{k: v for k, v in call.items()
                                              if v}})
        q = Question(self._next_question, title, detail,
                     asyncio.get_running_loop().create_future())
        self._next_question += 1
        self._questions.append(q)
        self._show_question()
        if self._doing is not None:
            await self._doing(agents.WAITING)
        try:
            allowed = await q.answer
        finally:
            if q in self._questions:
                self._questions.remove(q)
                self._show_question()
        if allowed is None:
            return None
        if self._doing is not None:
            await self._doing("")
        return once["allow_once"] if allowed else refuse

    def answer(self, question_id: int, allow: bool) -> bool:
        """The user's answer to question *question_id*; False when it is no
        longer the one shown."""
        q = self._questions[0] if self._questions else None
        if q is None or q.id != question_id or q.answer.done():
            return False
        q.answer.set_result(bool(allow))
        self._questions.remove(q)
        self._show_question()
        return True

    def _drop_questions(self) -> None:
        had, self._questions = self._questions, []
        for q in had:
            if not q.answer.done():
                q.answer.set_result(None)
        if had:
            self._show_question()

    def _show_question(self) -> None:
        q = self._questions[0] if self._questions else None
        self._tell({"t": "question", "question": None if q is None else {
            "id": q.id, "by": self.kind.title, "title": q.title,
            "detail": q.detail}})

    # ── Ending ──

    async def _watch(self) -> None:
        """Report an agent that ends while nothing is asked."""
        await self._proc.wait()
        if self._current is None and not self._failing:
            self.stop_soon(await self._why(ConnectionError()))

    def stop_soon(self, why: str | None = None) -> asyncio.Task:
        """End the agent; *why* is told when it was not the user's wish."""
        if self._stopping is None:
            self._stopping = asyncio.create_task(self._stop(why))
        return self._stopping

    @property
    def ending(self) -> bool:
        return self._stopping is not None

    async def stop(self) -> None:
        await self.stop_soon()

    async def _stop(self, why: str | None) -> None:
        self._drop_questions()
        self._current = None
        if self._unseat is not None:
            await self._unseat(self.conn)
        await self._end()
        self._tell({"t": "launch", "state": "gone", "name": self.kind.title,
                    "why": why})

    async def _end(self) -> None:
        """End the process and everything it started, and tidy up."""
        me = asyncio.current_task()
        for task in self._tasks:
            if task is not me:
                task.cancel()
        self._tasks = []
        proc = self._proc
        if proc is not None:
            if self._acp is not None:
                try:
                    await asyncio.wait_for(self._acp.close(), 1)
                except Exception:
                    pass
            try:
                proc.stdin.close()
            except Exception:
                pass
            await self._gone(proc, EXIT_TIMEOUT_S)
            if self._held is not None:
                # The leash now ends the whole group.
                os.close(self._held)
                self._held = None
            elif proc.returncode is None:
                await self._kill_tree(proc)
            if not await self._gone(proc, KILL_TIMEOUT_S):
                proc.kill()
                await proc.wait()
            self._log(f"agent: {self.kind.title} ended "
                      f"(exit code {proc.returncode})")
        elif self._held is not None:
            os.close(self._held)
            self._held = None
        if self._private is not None:
            shutil.rmtree(self._private, ignore_errors=True)

    @staticmethod
    async def _gone(proc, timeout: float) -> bool:
        try:
            await asyncio.wait_for(proc.wait(), timeout)
        except TimeoutError:
            return False
        return True

    @staticmethod
    async def _kill_tree(proc) -> None:
        """Windows: the agent's children go with it."""
        try:
            killer = await asyncio.create_subprocess_exec(
                "taskkill", "/F", "/T", "/PID", str(proc.pid),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            await killer.wait()
        except OSError:
            proc.kill()


def _client(run: Launched):
    """What the agent may call on grafli: tell it, and ask the user. No file
    and no terminal of grafli's is offered."""
    import acp
    from acp import schema

    class Client(acp.Client):
        def on_connect(self, conn) -> None:
            pass

        async def session_update(self, session_id, update, **_) -> None:
            run.heard(update.model_dump(by_alias=True, exclude_none=True,
                                        mode="json"))

        async def request_permission(self, session_id, tool_call, options,
                                     **_):
            chosen = await run.ask(
                tool_call.model_dump(by_alias=True, exclude_none=True,
                                     mode="json"),
                [{"kind": o.kind, "optionId": o.option_id} for o in options])
            outcome = (schema.DeniedOutcome() if chosen is None
                       else schema.AllowedOutcome(option_id=chosen))
            return schema.RequestPermissionResponse(outcome=outcome)
    return Client()
