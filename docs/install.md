# Install

## Requirements

- Python **3.12+**
- PySide6 (Qt **6.7+**)

PySide6 is pulled in automatically by `pip` and ships pre-built wheels for
macOS, Linux, and Windows on supported Python versions, so no Qt build step
is required.

## From PyPI

```bash
pip install grafli
```

To run grafli on a `.grafli` file:

```bash
grafli my-diagram.grafli
```

Without arguments, grafli opens your scratch board —
`~/grafli-scratch.grafli`, created on first launch and autosaved like any
other board, so a quick sketch survives closing the window.

## In an isolated environment

If you don't want grafli's Qt dependency in your global site-packages,
install it with [pipx](https://pipx.pypa.io/):

```bash
pipx install grafli
```

## From source

```bash
git clone https://github.com/MisterGC/grafli.git
cd grafli
pip install -e .[dev]
pytest
```

The `dev` extra installs the test dependencies.

## The live board

`grafli serve`, which shows boards live in a browser tab, and the agent you
ask from the desktop app need four more packages (Starlette, uvicorn,
websockets, agent-client-protocol):

```bash
pip install 'grafli[serve]'
```

## Updating

```bash
pip install --upgrade grafli
```

Release notes are kept in the [changelog](https://github.com/MisterGC/grafli/blob/main/CHANGELOG.md).
