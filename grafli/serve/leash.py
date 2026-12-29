"""Runs an agent so that it never outlives the app that started it.

``python leash.py <fd> <command> [args…]`` starts *command* in a process
group of its own, on this process's stdin, stdout and stderr, and waits for
one of two things: the command ends, or the pipe on *fd* closes. The app
holds the pipe's other end, so it closes when the app stops the agent and
also when the app dies without stopping anything: Gemini CLI keeps running
with a closed stdin. Either way the whole group is ended, the agent's own
children with it, and the command's exit code is passed on.

POSIX only, and standard library only: it is run by its path, not imported.
"""

from __future__ import annotations

import os
import select
import signal
import subprocess
import sys
import threading
import time

# How long the group has to end by itself after SIGTERM.
GRACE_S = 2.0


def _signal(group: int, sig: int) -> bool:
    """Send *sig* to *group*; False once nobody is in it."""
    try:
        os.killpg(group, sig)
    except (ProcessLookupError, PermissionError):
        # macOS answers EPERM for a group that holds only a zombie.
        return False
    return True


def end_group(group: int, grace: float = GRACE_S) -> None:
    if not _signal(group, signal.SIGTERM):
        return
    deadline = time.monotonic() + grace
    while time.monotonic() < deadline:
        if not _signal(group, 0):
            return
        time.sleep(0.02)
    _signal(group, signal.SIGKILL)


def main(argv: list[str]) -> int:
    held, command = int(argv[0]), argv[1:]
    try:
        child = subprocess.Popen(command, start_new_session=True)
    except OSError as e:
        print(f"cannot start {command[0]}: {e.strerror}", file=sys.stderr)
        return 127
    # Only the agent holds its stdin and stdout from here on, so the app
    # sees them close when the agent closes them.
    null = os.open(os.devnull, os.O_RDWR)
    os.dup2(null, 0)
    os.dup2(null, 1)
    ended, ending = os.pipe()

    def wait() -> None:
        child.wait()
        os.close(ending)
    threading.Thread(target=wait, daemon=True).start()
    select.select([held, ended], [], [])
    end_group(child.pid)
    code = child.wait()
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
