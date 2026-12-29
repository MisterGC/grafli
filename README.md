# grafli

A keyboard-driven, plain-text diagram tool for developers.

grafli lets you sketch architecture diagrams, code-review notes, and design
sketches without leaving the keyboard. Files are line-oriented `.grafli` text
that diffs cleanly in git and that LLMs can read and produce reliably.

![grafli — graph + code-mode notes in one diagram](https://raw.githubusercontent.com/MisterGC/grafli/main/docs/assets/screenshots/hero.png)

> Documentation and feature tour: **<https://grafli.mistergc.dev>**

## Pair grafli with your AI

grafli isn't just a diagram editor — it's the canvas your coding agent
uses to communicate complex systems back to you. The bundled **grafli
skill** teaches the agent how to produce idiomatic `.grafli` files —
proper layouts, semantic edge labels, code-mode notes for
review-oriented diagrams, plus a "plan before you write" loop that
keeps the output focused and readable.

Extract the skill from your installed copy and point your agent at it:

```bash
# Save to a file, or pipe straight into the right place for your tool.
grafli skill -o SKILL.md
grafli skill --where        # path of the bundled SKILL.md
grafli skill --help         # install URLs for Claude Code, OpenCode, Codex
```

| AI tool | Where the skill goes | Docs |
|---------|---------------------|------|
| Claude Code | `~/.claude/skills/grafli/SKILL.md` | <https://code.claude.com/docs/en/skills> |
| OpenCode | `~/.config/opencode/skills/grafli/SKILL.md` | <https://opencode.ai/docs/skills> |
| Codex CLI | append to `~/.codex/AGENTS.md` | <https://agents.md/> |

Once installed, ask your agent to "draw a diagram of …", "visualize the
data flow in this module", or "sketch the OAuth callback as a grafli" —
the skill triggers and produces a `.grafli` you can open in the
desktop app or render headless via `grafli render`.

## Install

```bash
pip install grafli
grafli my-diagram.grafli
grafli                      # no file? opens your scratch board
```

Requirements: Python 3.12+, PySide6 (Qt 6.7+).

## Design philosophy

- **Keyboard-first.** Modal editing in the spirit of vim — Select, Rect, Text,
  Connect — composes a small set of keystrokes into rich diagrams. Prefer the
  mouse? The standard control scheme has menus, a toolbar, right-click and the
  shortcuts you know from other apps; grafli asks on the first start, and
  switches at any time.
- **Less is more.** Three primitives (boxes, arrows, notes) plus visible
  containment cover the cases that matter, without a menu maze.
- **Text for AI, git, humans.** `.grafli` files are line-oriented plain text;
  there are no binary blobs and no cloud dependency.

## Capabilities at a glance

- Modal vim-style editing with directional creation (one keystroke spawns a
  connected neighbor box or note).
- Semantic edge labels — prefixes such as `call:`, `data:`, `event:`,
  `verify:`, `risk:` render as colored chips and tint their arrow.
- Connector routing — straight by default, `!spline` for a curve, `!ortho`
  for a right-angle stair that slides clear of boxes in its way. Anchors
  are derived from the layout rather than stored, so a board renders the
  same in the app and in `grafli render`. `~from=right ~to=left` pins the
  sides a connector leaves and enters by (`top` / `right` / `bottom` /
  `left`), which also draws a U-turn without a helper box. `!dot` ends a
  connector in a dot instead of an arrowhead.
- Code-mode notes — minimal pseudocode for review-oriented diagrams: a
  bold function signature on the first line, control/effect keywords
  (`if`, `for`, `call`, `emit`, …) in blue, contract keywords (`pre`,
  `post`, `verify`, `risk`, …) in red, and clickable `@file:line` refs.
- Sketchnote symbols — a curated 30-symbol vocabulary (20 semantic actors
  and concepts, 10 emphasis marks) drawn from one hand-editable SVG sheet:
  `*lightbulb` fills a node, `*lead:lock` sits beside the label,
  `*badge:flame` overlays a corner, and `*badge:3` numbers a sequence
  (0–99; `*solid-3` fills the disc). Picked visually via style mode → <kbd>i</kbd>.
- Tasks (`T:` / `TODO:`), questions (`Q:` / `QUESTION:`, both
  case-insensitive), and threaded discussions inside notes.
- Find and focus — combine these at will:
  - **Subgraph focus** (<kbd>B</kbd>) — fade everything not reachable from
    the selection; cycle direction (incoming / outgoing / both) and
    depth (1-hop / unlimited).
  - **Connectivity heatmap** (<kbd>A</kbd>) — color boxes by graph arrows
    to find hot spots; further presses show the overlay files a script
    wrote beside the board (test results, churn, …).
  - **Dim connectors** (<kbd>,</kbd>) / **dim notes**
    (<kbd>Shift</kbd>+<kbd>N</kbd>) — fade arrows or text-notes to 8%
    opacity to read the rest.
  - **Minimap** (<kbd>M</kbd>) — corner overview with boxes, notes, and
    connector density.
- Jump labels and graph navigation — every visible element is one or two keys
  away; hold <kbd>Alt</kbd> to follow connectors edge by edge.
- Sub-graflis — link any node to a deeper diagram in its own file.
- Share as one page — `grafli export-html` writes a board and every board
  reachable from it into a single offline HTML file: zoom into levels, peek
  at docs, switch overlays and play the tours in any browser.
- Live in a browser tab — `grafli serve <dir>` pushes every change to a
  board, from the app, an editor or an agent, to the tabs open on it on your
  network or VPN; a watch, an edit and a present link per board, each with
  its own key. The others follow the presenter's view, see each other's named
  cursors and a laser (`k`); none of that is written to the file. Guests edit
  with the mouse: click, double-click to rename, drag to move, drag from an
  edge to connect, right-click for a `Q:` question. With `--reveal` a
  prepared board shows only its title until the presenter reveals it by jump
  label (`v`), in any order. A Claude Code session you already run connects
  as the boards' agent (`grafli agent`, over MCP): the tabs show it by name,
  and as gone when it drops. Plain language on the tab's `:` line, or the
  **ask** chip on a selection, goes to it; with none connected the tab says
  so. Its edits glow with its name and undo per
  author; a change of more than 5 elements waits as a proposal the presenter
  takes with <kbd>Enter</kbd> or drops with <kbd>x</kbd>.
- Ask an agent from the app — pick Gemini CLI or Claude, type a sentence
  after `:` or ask about an element, and the edit lands on the open board. It
  asks you before it does anything but work on the board. See
  [Pair grafli with your AI](https://grafli.mistergc.dev/ai/).
- Bookmarks & flows — save labeled viewpoints (semantic anchors, not pixel
  coords) and string them into guided tours: step through, auto-play, present
  fullscreen (<kbd>F5</kbd>), or export a slide PDF (`grafli export … --flow`).
  Plain text, so an AI can author an explanatory tour through a big graph.
- Markdown resources — attach a markdown note to any element and edit it in
  [textli](https://github.com/MisterGC/textli), grafli's full-window Markdown
  editor (its own project, bundled as a dependency).
- Images as first-class nodes — paste or drag in raster and `.svg` files
  (in-tree files are referenced in place, external ones copied into the
  board's vault), press <kbd>i</kbd> to place an SVG mockup that opens in
  your drawing app, and let the file watcher refresh every external edit
  live on the board. SVGs render vector-crisp at any zoom and in exports.
- Auto-save and external file watching — open a `.grafli` next to your
  editor; changes flow both ways.
- Scratch board — start `grafli` with no file and you land on a persistent
  `~/grafli-scratch.grafli`, autosaved like any other board, so a quick
  sketch is still there next time.
- Light and dark themes — the same warm paper style in two grounds, switched
  live with the sun/moon button or
  <kbd>⌘</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> and remembered across restarts.
  `%color` tokens are semantic, so a board reads correctly in either theme.
- Yank as PNG (<kbd>Y</kbd>), SVG export (<kbd>Ctrl</kbd>+<kbd>E</kbd>).

## File format

```text
@ box frontend "Frontend" 100,100 160x60 %secondary
@ box backend  "Backend"  320,100 160x60 %primary
@ box db       "Database" 320,240 160x60 %subtle

@ arrow frontend -> backend "REST API"
@ arrow backend  -> db      "data: queries" !dashed

@ note 100,240 "SPA with React"
@ note logic 100,320 """
code:
handleRequest(req) -> Response
pre req.id is set
call validate(req)
emit RequestAccepted(req.id)
return ok  @api/handler.py:42
"""
```

| Element | Syntax |
|---------|--------|
| Box   | `@ box <id> "<label>" <x>,<y> <w>x<h> [color] [^anchor] [~size] [!style] [~status=<text>[:color]] [>parent]` |
| Arrow | `@ arrow <from> <op> <to> ["label"] [!style] [!routing] [!dot] [~size] [~from=<side>] [~to=<side>]` |
| Note  | `@ note [<id>] <x>,<y> "<text>" [color] [~size] [!style] [>parent]` |

Arrow operators: `->` right, `<-` left, `<->` both, `--` none.

Triple-quoted block notes are supported when a note contains quote characters
or spans multiple lines.

## Keybindings (selection)

These are the vim scheme's keys. The standard scheme's controls — menus,
toolbar, right-click, Ctrl/⌘+C, Delete, F2 — are on the
[standard controls](https://grafli.mistergc.dev/standard-controls/) page.

| Key | Action |
|-----|--------|
| <kbd>v</kbd> / <kbd>n</kbd> / <kbd>t</kbd> / <kbd>c</kbd> | Switch mode: Select / Rect / Text / Connect |
| <kbd>Shift</kbd>+click in `n`/`t` mode | Stay in create mode for rapid placement |
| <kbd>h</kbd> <kbd>j</kbd> <kbd>k</kbd> <kbd>l</kbd> | Move selection (vim directions) |
| <kbd>Ctrl</kbd>+<kbd>h</kbd>/<kbd>k</kbd>/<kbd>l</kbd> | Create connected box (left/up/right) |
| <kbd>Alt</kbd> (hold) | Graph navigation — follow connectors |
| <kbd>/</kbd> | Search by label |
| <kbd>Ctrl</kbd>+<kbd>J</kbd> | Jump mode (all visible items) |
| <kbd>B</kbd> / <kbd>Shift</kbd>+<kbd>B</kbd> | Subgraph focus (cycle direction / toggle depth) |
| <kbd>,</kbd> / <kbd>Shift</kbd>+<kbd>N</kbd> | Dim arrows / dim notes (focus on the rest) |
| <kbd>Y</kbd> / <kbd>Ctrl</kbd>+<kbd>E</kbd> | Yank PNG to clipboard / Export SVG |
| <kbd>⌘</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> | Toggle light / dark theme |
| <kbd>F1</kbd> | In-app cheat sheet and text-annotation reference |

The full set is in the in-app <kbd>F1</kbd> dialog and on the documentation site;
[grafli at a glance](https://grafli.mistergc.dev/at-a-glance.html) shows every
key grouped by mode, and how to work with your agent, on one page.

## Project

- Documentation: <https://grafli.mistergc.dev>
- Source: <https://github.com/MisterGC/grafli>
- Issues: <https://github.com/MisterGC/grafli/issues>

## License

MIT
