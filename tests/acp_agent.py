"""A scripted agent for the tests: speaks the Agent Client Protocol on stdin
and stdout as Gemini CLI and Claude's adapter do, starts the MCP server it is
handed, and does what the request's words say. Standard library only.

``ACP_LOG`` names a file it writes what it was given to; ``ACP_START`` makes
its start go wrong (``login``, ``plan``, ``die``, ``version``, ``nomode``,
``silent``).
"""

import json
import os
import signal
import subprocess
import sys
import time

START = os.environ.get("ACP_START", "")
MODE = os.environ.get("ACP_MODE", "auto")


def log(**what):
    with open(os.environ["ACP_LOG"], "a", encoding="utf-8") as f:
        f.write(json.dumps(what) + "\n")


def send(msg):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", **msg}) + "\n")
    sys.stdout.flush()


def receive():
    line = sys.stdin.readline()
    if not line:
        log(event="stdin closed")
        if os.environ.get("ACP_LINGER"):
            # As Gemini CLI does: a closed stdin does not end it.
            time.sleep(120)
        sys.exit(0)
    return json.loads(line)


class Tools:
    """The MCP server the client handed over."""

    def __init__(self, server):
        env = dict(os.environ, **{e["name"]: e["value"]
                                  for e in server["env"]})
        self.proc = subprocess.Popen([server["command"], *server["args"]],
                                     env=env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True)
        self.n = 0
        got = self.rpc("initialize", {"protocolVersion": "2025-06-18",
                                      "capabilities": {}})
        listed = self.rpc("tools/list", {})
        log(event="tools", pid=self.proc.pid,
            names=[t["name"] for t in listed["tools"]],
            capabilities=got["capabilities"])

    def rpc(self, method, params):
        self.n += 1
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n,
                                          "method": method,
                                          "params": params}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())["result"]

    def call(self, name, **args):
        got = self.rpc("tools/call", {"name": name, "arguments": args})
        return [c.get("text", "") for c in got["content"]]


class Agent:
    def __init__(self):
        self.tools = None
        self.asked = 0
        self.cancelled = False

    def say(self, text):
        send({"method": "session/update", "params": {
            "sessionId": "s1", "update": {
                "sessionUpdate": "agent_message_chunk",
                "content": {"type": "text", "text": text}}}})

    def ask(self, title, kind="read", options=None, **more):
        self.asked += 1
        send({"id": f"q{self.asked}", "method": "session/request_permission",
              "params": {"sessionId": "s1", "toolCall": {
                  "toolCallId": f"t{self.asked}", "title": title,
                  "kind": kind, "status": "pending", **more},
                  "options": options or [
                      {"optionId": "always", "name": "Always",
                       "kind": "allow_always"},
                      {"optionId": "once", "name": "Yes",
                       "kind": "allow_once"},
                      {"optionId": "no", "name": "No",
                       "kind": "reject_once"}]}})
        while True:
            msg = receive()
            if msg.get("method") == "session/cancel":
                self.cancelled = True
            if msg.get("id") == f"q{self.asked}":
                log(event="answer", outcome=msg["result"]["outcome"])
                return msg["result"]["outcome"]

    def add(self, *lines):
        meta, text = self.tools.call("read_board")
        got = self.tools.call("write_board",
                              base_version=json.loads(meta)["version"],
                              text=text + "".join(f"{ln}\n" for ln in lines),
                              about="more boxes")
        log(event="wrote", got=got)

    def until_cancelled(self):
        while not self.cancelled:
            self.cancelled = receive().get("method") == "session/cancel"
        self.cancelled = False
        log(event="cancelled")

    def turn(self, text):
        request = text.rsplit(":\n", 1)[-1]
        if "add a cache" in request:
            self.add('@ box cache "Cache" 120,160 120x60')
            time.sleep(float(os.environ.get("ACP_AFTER_WRITE", 0)))
        elif "six boxes" in request:
            self.add(*(f'@ box n{i} "N{i}" {i * 140},300 120x60'
                       for i in range(6)))
        elif "read the notes" in request:
            got = self.ask("notes.txt", rawInput={"path": "/etc/notes.txt"})
            self.say(f"answer: {got.get('optionId') or got['outcome']}")
        elif "peek" in request:
            send({"method": "session/update", "params": {
                "sessionId": "s1", "update": {
                    "sessionUpdate": "tool_call", "toolCallId": "p1",
                    "title": "/etc/passwd", "kind": "read",
                    "status": "in_progress"}}})
            self.until_cancelled()
        elif "only for good" in request:
            got = self.ask("notes.txt", options=[
                {"optionId": "always", "name": "Always",
                 "kind": "allow_always"},
                {"optionId": "no", "name": "No", "kind": "reject_once"}])
            self.say(f"answer: {got.get('optionId')}")
        elif "ask and wait" in request:
            got = self.ask("rm -rf /", kind="execute")
            self.until_cancelled()
            return "cancelled"
        elif "wait then write" in request:
            self.until_cancelled()
            self.add('@ box late "Late" 120,160 120x60')
            return "cancelled"
        elif "wait" in request:
            self.until_cancelled()
            return "cancelled"
        elif "ignore cancel" in request:
            time.sleep(120)
        elif "die" in request:
            print("the model went away", file=sys.stderr, flush=True)
            os._exit(3)
        else:
            self.say("Let me see. ")
            self.say("Two boxes, one arrow.")
        return "end_turn"

    def run(self):
        while True:
            msg = receive()
            method, params = msg.get("method"), msg.get("params") or {}
            log(event=method, params=params)
            if method == "initialize":
                if START == "silent":
                    time.sleep(120)
                if START == "die":
                    print("no such model", file=sys.stderr, flush=True)
                    os._exit(7)
                result = {"protocolVersion": 9 if START == "version" else 1,
                          "agentCapabilities": {}}
            elif method == "session/new":
                if START in ("login", "plan"):
                    data = {"reason": "claude_subscription_not_supported"}
                    send({"id": msg["id"], "error": {
                        "code": -32000, "message": "Authentication required",
                        **({"data": data} if START == "plan" else {})}})
                    continue
                self.tools = Tools(params["mcpServers"][0])
                result = {"sessionId": "s1", "modes": {
                    "currentModeId": MODE, "availableModes": [
                        {"id": m, "name": m} for m in ("auto", "default")]}}
            elif method == "session/set_mode":
                if START == "nomode":
                    send({"id": msg["id"], "error": {
                        "code": -32602, "message": "no such mode"}})
                    continue
                result = {}
            elif method == "session/prompt":
                result = {"stopReason": self.turn(params["prompt"][0]["text"])}
            else:
                continue
            send({"id": msg["id"], "result": result})


if __name__ == "__main__":
    if os.environ.get("ACP_LINGER"):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    log(event="start", pid=os.getpid(), argv=sys.argv[1:], cwd=os.getcwd(),
        files=os.listdir("."), policy=next(
            (open(a, encoding="utf-8").read() for a in sys.argv
             if a.endswith("policy.toml")), None),
        claudecode=os.environ.get("CLAUDECODE"),
        executable=os.environ.get("CLAUDE_CODE_EXECUTABLE"))
    Agent().run()
