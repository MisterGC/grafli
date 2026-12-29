# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Ask an installed agent from the desktop app.** Pick Gemini CLI or Claude
  with `g a`, on the Agent menu or under ✦ in the status bar: the app starts
  it, names it, and sends it what you type after `:` or ask about an element.
  No Claude Code session with a special flag is needed. Its edits land on the
  open board as before, marked and undoable, a big one as a proposal. The app
  shows it working until it is finished, and `Shift+X` cancels the request.
  It works the board with grafli's tools only; before it reads a file or the
  web the app shows you the question, and commands and file writes are not
  offered to it. An agent that does not start, needs a login or stops halfway
  is reported, and none is left running when the app closes. Claude needs an
  Anthropic API key or Console login. The agent is started over the Agent
  Client Protocol and needs the `serve` extra. Connecting a Claude Code
  session you run stays possible, and `grafli agent` can be added to any
  agent as a plain MCP server to ask from its own command line.
  ([#357](https://github.com/MisterGC/grafli/issues/357))
- **A standard control scheme beside the vim keys.** The desktop app can be
  driven with a menu bar, a toolbar, a right-click menu for whatever is
  under the pointer, and the shortcuts other apps use: Ctrl/⌘+C, X and V,
  Ctrl/⌘+Z and Ctrl/⌘+Shift+Z, Ctrl/⌘+A, Ctrl/⌘+F, Delete, the arrow
  keys to move, F2 to rename. No single letter runs a command there, and
  notes and long texts are edited in plain text fields instead of textli's
  vim editors. The first start asks which scheme to use; Help ▸ Control
  scheme, the Tools panel's Controls button or the F1 help switch it at any
  time without a restart or losing the open board, and the choice is kept
  in the settings beside the theme. The vim scheme is unchanged. Panning
  in the standard scheme is the middle button or Space+drag, since the right
  button opens the menu. The board's agent is there too: Ctrl/⌘+L opens the
  agent line, Ctrl/⌘+Shift+L or a right-click asks about an element, and the
  Agent menu takes or drops its proposal and undoes its edit. The F1 help,
  the "at a glance" page and the docs follow the scheme: the website has the
  standard controls, a standard "Navigating graphs" guide and a standard
  "at a glance" page beside the vim ones.
  ([#352](https://github.com/MisterGC/grafli/issues/352))
- **`grafli serve <dir>` — a board live in a browser tab on your network
  or VPN.** A worker process draws the board with the app's own view, as
  `grafli export-html` does, and the server pushes the drawing to every tab
  on the board each time its file changes — measured at under 0.1 s from
  the write to the drawing in the tab. It listens on the address given with
  `--host` (127.0.0.1 without it, never every interface unless told), and
  prints a watch link and an edit link per board with different keys after
  the `#`. Edits from an edit link's tab are small operations merged into
  the file through the same three-way merge as the app's. Needs the new
  `serve` extra: `pip install 'grafli[serve]'`.
  ([#262](https://github.com/MisterGC/grafli/issues/262))
- **Build a board in the live tab with the keyboard.** An edit link's tab
  takes the app's letters: `f` puts a jump label on every element in view,
  `o` / `O` (or Ctrl+arrow) adds a box beside the selection, connected from
  it, `c` connects the selection to a box by its jump label, `e` renames,
  `x` deletes, `u` undoes your own last edit (what others changed since
  stays), and `:` opens a command line that takes grafli lines such as
  `@ box cache "Cache"`. Each edit shows a dashed placeholder until the
  drawing that holds it arrives.
  ([#263](https://github.com/MisterGC/grafli/issues/263))
- **See who is in the live tab, follow the presenter, point with a laser.**
  `grafli serve` prints a third link per board, **present**, for the person
  presenting. Every other tab follows the presenter's tab — its view, and
  along into a level or another board — until **Stop following** in the bar
  (or your own pan or zoom); **Follow** brings it back. Each tab's pointer
  shows on the others as a cursor with its name, `k` turns on a laser trail
  everyone sees, and "You: …" in the bar sets your name. None of it is
  written to the board file.
  ([#264](https://github.com/MisterGC/grafli/issues/264))
- **Edit the live tab with the mouse, no keys to learn.** In an edit or
  present link's tab a click selects, a double-click renames, a drag moves a
  box (into the box you let go over, which grows to hold it), a drag from a
  box's edge draws an arrow to the box you let go over, and a right-click
  asks a `Q:` question beside the box or at the point. Each goes through the
  same merge as the keys' edits and shows in every tab on the board; a watch
  link's tab gets none of them.
  ([#265](https://github.com/MisterGC/grafli/issues/265))
- **Reveal mode: a prepared board starts hidden and you uncover it as you
  talk.** `grafli serve --reveal` shows every board with only its title
  (the note with the id `title`); in the present link's tab `v` puts a jump
  label on each hidden element and typing one reveals it — a box, a
  container with what it holds — and `+` right after adds what an arrow
  connects it to. `Shift+V` turns reveal mode on and off at any time. The
  other tabs get a drawing without the hidden elements, so nothing hidden
  reaches them; the presenter sees the rest as faint dashed outlines. What
  is hidden is never written to the board file.
  ([#266](https://github.com/MisterGC/grafli/issues/266))
- **Connect a Claude Code session you run as the boards' agent.**
  `grafli agent` is an MCP server Claude Code starts with each session
  (`claude mcp add -s user grafli -- grafli agent`); `/mcp__grafli__connect`
  joins the running `grafli serve`, and every tab shows the agent in the
  bar by name. The session reads a board (text, version, the presenter's
  selection and view), writes it through the same merge as every tab's
  edit, and gets it drawn as a PNG. A request pushed from the board reaches
  the session as a Claude Code channel message, in a session started with
  `--dangerously-load-development-channels server:grafli`. When the session
  drops, the tabs show the agent as gone until it, or another, connects
  again. grafli never starts a session itself.
  ([#267](https://github.com/MisterGC/grafli/issues/267))
- **See the agent's edits by name, undo them alone, and take big ones
  when you're ready.** What the agent adds or changes glows in its purple
  in every tab for a few seconds, tagged with its name and the version.
  In the present link's tab, Shift+U undoes the agent's last edit and keeps
  what you changed after it. A change of more than 5 elements leaves the
  file alone and shows as a proposal: a banner and dashed outlines of what
  it adds, changes and removes; Enter takes it, x drops it, and the agent
  hears which. The agent can undo its own last edit too (`undo_board`).
  ([#268](https://github.com/MisterGC/grafli/issues/268))
- **Ask the agent from the live tab, in plain language.** On the tab's `:`
  line, anything that isn't a grafli line — "add a cache between api and
  db" — goes to the connected session, and its answer comes back as an edit
  on the board. The **✦ ask** chip beside a selection (or `a`) asks about
  that element, and the session hears which one. The line says as you type
  whether the text is applied or goes to the agent. With no session
  connected, or one that dropped, the tab says so and nothing is sent
  later.
  ([#269](https://github.com/MisterGC/grafli/issues/269))
- **See that the agent is working on your request.** From the moment a
  request is sent until the agent's edit, proposal or undo lands, every
  tab shows "✦ <agent> is working on: <request>", with "reading the board"
  or "rendering the board" while it does so. After two minutes without an
  answer the line says so, and it goes once the session is gone, so a long
  request no longer looks like it never arrived.
  ([#295](https://github.com/MisterGC/grafli/issues/295))
- **The boards' agent knows how to author a board, with nothing installed
  in its session.** A Claude Code session connected through `grafli agent`
  got the board's tools but none of the grafli skill, so it drew boards
  without the skill's rules: relations first, encodings, kinds, layout.
  The bridge now hands the session the skill as it ships with grafli,
  through a new `authoring_guide` tool: the core guidance, or one of its
  reference files such as `format.md` for the full syntax. What the
  session hears when Claude Code starts the bridge, and the reply to
  `/mcp__grafli__connect`, both tell it to read the guide before its first
  edit, unless the skill is already loaded there.
  ([#302](https://github.com/MisterGC/grafli/issues/302))
- **Talk to the board's agent from the desktop app, as from the live
  tab.** Press `:` in the app and it hosts the board the way `grafli serve`
  does, so a Claude Code session connects with `/mcp__grafli__connect`
  without `grafli serve` started by hand; the status bar names the agent,
  or says none is connected. On the `:` line a grafli line such as
  `box cache "Cache"` is applied at once (`u` undoes it) and plain language
  goes to the agent; `Shift+A` asks about the selected element. The app
  shows what the agent is working on until its edit lands, the edit glows
  in purple with its name, `Shift+U` takes back the agent's last edit and
  leaves yours, and a change of more than five elements waits as a
  proposal that `Enter` takes and `x` drops. Guests open the board's edit
  or watch link, copied from the agent's menu in the status bar, and see
  the same board, the agent's edits and the working line. The app hosts on
  this machine only unless started with `grafli --host <address>`; it
  needs the `serve` extra and says so without it.
  ([#353](https://github.com/MisterGC/grafli/issues/353))
- **The installed skill carries the example boards it points to.** The
  skill's playbooks tell the agent to copy boards such as
  `examples/architecture.grafli`, but `grafli skill install` copied only
  the skill and its reference files, so outside a grafli clone the agent
  could not open them. It now also copies every board the skill names,
  with its `-res` folder, into an `examples/` folder beside `SKILL.md`,
  and `grafli skill check` reports an install without them as out of
  date.
  ([#308](https://github.com/MisterGC/grafli/issues/308))
- **The skill draws state machines.** A new entry in its encoding
  catalogue answers "which states can it be in, and what moves it between
  them?": one box per state and an arrow for every transition, the error
  and retry ones too, each labelled `event [guard] / action`, such as
  `error [retries left] / retries -= 1`. The start is a small round dot,
  end states are round, a transition that stays in its state loops on the
  box.
  ([#308](https://github.com/MisterGC/grafli/issues/308))
- **`grafli fmt` — canonical form for hand- and agent-authored boards.**
  Boards written outside the app never pass through its save path, so their
  coordinates and token spacing drift from what the app would write and the
  next in-app save shows up as a noisy diff. `grafli fmt <file>` rewrites a
  board exactly as the app's save would — integer coordinates, canonical
  token order and spacing — preserving line order, comments, and blank
  lines; `--check` makes it a CI gate. Files with malformed lines are left
  untouched and the offending lines reported.
  ([#20](https://github.com/MisterGC/grafli/issues/20))
- **`grafli layout <file>` — the layered layout without the app.** The
  layout the app runs on <kbd>=</kbd> had no command, so agents placed
  every coordinate by hand. `grafli layout` rewrites a board's box
  coordinates with it: each container's boxes ranked by their arrows —
  an arrow into a box's contents counts for that box, so containers rank
  by what runs between them — and containers grown to fit. A box marked
  `!pin` keeps its position and the others are placed around it, in the
  app's <kbd>=</kbd> too. A second run moves nothing, so `--check` can
  gate a board; `--direction ltr|ttb` fixes the flow. The shared layout
  now spaces boxes in whole grid steps, lays top-level containers out
  before the root, and picks a container's flow by what fits it.
  ([#256](https://github.com/MisterGC/grafli/issues/256))
- **`grafli diagnose` reports boxes that relate to nothing.** A board
  drawn as a list passed every check. Two warnings now name it:
  `unrelated-children` for a container of 4 or more boxes with no arrow
  between any two of them (an arrow into a nested container counts for
  that container), and `unrelated-board` for a board of 4 or more boxes
  where more than half touch no arrow. Annotation arrows from notes do
  not count as relations; containers are not counted as boxes. On a
  matrix or a strip, where position is the relation, the warning can be
  acknowledged.
  ([#259](https://github.com/MisterGC/grafli/issues/259))
- **`grafli diagnose` reports arrow labels on top of each other.** Two
  arrows that cross could put their labels in the same spot, and
  diagnose said nothing — it only checked a label against boxes. The
  warning `arrow-labels-overlap` now names both arrows. It reads the
  labels from the board drawn as the canvas draws it, so a label on a
  routed or stacked arrow is checked where it actually sits, and a
  two-way pair's single label is not reported.
  ([#192](https://github.com/MisterGC/grafli/issues/192))
- **A blank board says how to start.** An empty board — fresh untitled
  buffer or empty file — paints a muted hint in the middle of the canvas
  (`n box · t note · i image`, `F1 all keys`) that vanishes the moment the
  first element lands. Painted view chrome only: it takes no clicks and
  never appears in renders or exports.
  ([#153](https://github.com/MisterGC/grafli/issues/153))
- **<kbd>g</kbd><kbd>u</kbd> goes back to the board you came from, as you
  left it.** Opening a board through a box's `&graph` sub-board or a
  `.grafli` `&link` remembers where you were; <kbd>g</kbd><kbd>u</kbd>
  returns there with the zoom, scroll and selection you left, instead of
  re-fitting the parent the way re-opening it or <kbd>Ctrl</kbd>+<kbd>6</kbd>
  would. On a board you did not enter that way it says "Already at the top".
  The status-bar breadcrumb shows the labels you entered through
  (`System › Combat › impact()`), and the <kbd>Ctrl</kbd>+<kbd>O</kbd> /
  <kbd>Ctrl</kbd>+<kbd>I</kbd> view history now belongs to each board, so it
  never jumps to places on a board you just left.
  ([#160](https://github.com/MisterGC/grafli/issues/160))
- **Links can open a board at one bookmark or element.** `&graph:<name>#<id>`
  and `&link:<path>.grafli#<id>` open the board framed on the bookmark
  `<id>` — or, without one, the element `<id>` — with it selected, so a map
  can point into one place of another board; <kbd>g</kbd><kbd>u</kbd> comes
  back. A missing id opens the board fitted and says
  "No element '<id>' in <file>". A board using such a link is written with a
  `#!grafli v3` header.
  ([#161](https://github.com/MisterGC/grafli/issues/161))
- **A box with a sub-board shows a miniature of it; <kbd>g</kbd><kbd>d</kbd>
  or <kbd>Return</kbd> zooms into it.** Once a `&graph` box is large enough on
  screen, its label moves to the top and the body shows the sub-board as it
  looks when you open it. The miniature is rendered on first need and kept
  until the sub-board file changes, so an edit to it shows within a second.
  <kbd>g</kbd><kbd>d</kbd> or <kbd>Return</kbd> plays a zoom into the box
  that hands over to the sub-board; <kbd>g</kbd><kbd>u</kbd> plays it in
  reverse. Zooming alone never switches boards. Exports, slides and bookmark
  thumbnails draw the box without the miniature, and a board without `&graph`
  boxes looks as before.
  ([#162](https://github.com/MisterGC/grafli/issues/162))
- **A box's doc shows one line on the canvas; <kbd>g</kbd><kbd>v</kbd> peeks
  the whole doc.** A box with `&doc:<name>` shows the doc's first sentence,
  cut to one line, below its label — once the box is shown in full detail and
  has room for the line; a box never grows for it. <kbd>g</kbd><kbd>v</kbd>
  opens a read-only panel beside the box with the whole doc, rendered like a
  Markdown note, at most twelve lines tall and scrollable; it moves nothing
  and <kbd>Esc</kbd> closes it. <kbd>E</kbd> still opens the doc in textli.
  Box docs are watched like note docs, so an edit to the file shows on the
  canvas and in an open panel within a second. On a box without a doc
  <kbd>g</kbd><kbd>v</kbd> says so. A board without box docs looks as
  before.
  ([#163](https://github.com/MisterGC/grafli/issues/163))
- **Arrows can carry a stable id.** An arrow line may end in `~id=<id>`
  (before a `# annotation`), so that a bookmark, a tour stop or an overlay
  can name one arrow. When a board on disk and the open board are merged,
  an arrow with an id is matched by it, so edits to two arrows between the
  same boxes no longer collide; an arrow without one is matched by its
  endpoints as before. A board using an arrow id is written with a
  `#!grafli v3` header; a board without one is written as before.
  ([#164](https://github.com/MisterGC/grafli/issues/164))
- **A tour stop can lie in another board, and a tour you leave waits for
  you.** A flow step `<board>#<bookmark>` — `<board>` the name of a
  sub-board of the flow's own board, or a path ending in `.grafli` relative
  to that board's file — is a stop in that board: playing
  it enters the board the way a link does (the breadcrumb shows it, stepping
  back climbs out again) and frames the bookmark with its caption. The flow
  stays on the board it starts on, and <kbd>Esc</kbd> ends it back there.
  During a tour, <kbd>g</kbd><kbd>d</kbd> or <kbd>Return</kbd> on a box with
  a level leaves the tour to look around; the Flows tab shows where it is
  paused, and <kbd>g</kbd><kbd>u</kbd> back resumes it at that stop. PDF and
  PPTX export, `grafli export --check` and `grafli render --step` take such
  stops from their own board. A board with one is written with a
  `#!grafli v3` header; tours on one board play and export as before.
  ([#165](https://github.com/MisterGC/grafli/issues/165))
- **<kbd>g</kbd><kbd>t</kbd> lists the tours through the selected box.**
  The picker shows each flow of the board with a stop that frames the box or
  one of the boxes it sits in, with the first such stop; picking one plays
  the tour from there. Without any, a toast says "no tour passes through"
  the box's label.
  ([#166](https://github.com/MisterGC/grafli/issues/166))
- **A tour stop can be an arrow.** A bookmark's focus may name an arrow by
  its `~id=`: the stop frames the arrow's two ends and, while the tour shows
  it, draws the arrow in the tour accent, twice as thick, with everything
  else dimmed — "this step is this call". `grafli render --bookmark` and the
  PDF/PPTX export draw it the same way, and `grafli export --check` takes the
  arrow id as resolved.
  ([#167](https://github.com/MisterGC/grafli/issues/167))
- **Overlay files colour a board with analysis data.** A script or agent
  writes `<stem>-res/<name>.overlay.json` — a title, the producer, a
  category or a value per element id, a note and code refs — and
  <kbd>A</kbd> cycles off → Connectivity → each overlay file by name → off.
  Elements without an entry draw hatched as "no data"; the legend card shows
  the categories or scale, a **stale** line when the file's `source`
  revision is not the repo's `HEAD`, and the selected element's note and
  refs (a click opens a ref). Editing the file recolours the board live.
  Nothing in the `.grafli` changes; a board without overlay files keeps the
  plain Connectivity toggle.
  ([#168](https://github.com/MisterGC/grafli/issues/168))
- **`grafli export-html` shares a whole map as one page.** It writes a board
  and every board reachable through `&graph` and `.grafli` `&link` into one
  self-contained HTML file — no server, no internet, fonts and images inside.
  Each board is the app's own SVG drawing, once plain and once per overlay
  file. In the browser you pan and zoom, click a box with a level to zoom
  into it, go back up with **↑ Back**, <kbd>Backspace</kbd> or
  <kbd>g</kbd><kbd>u</kbd> along a breadcrumb, peek at a box's doc, and
  switch overlays with their legend and notes. Code refs stay plain text.
  The export prints its size and warns above 20 MB; **HTML** in the side
  panel's Export section does the same from the app.
  ([#169](https://github.com/MisterGC/grafli/issues/169))
- **The exported page plays the tours.** Pick a tour from the **Tour**
  selector and a player card steps through it: **‹ Prev** / **Next ›**,
  **▶ Play** / **❚❚ Pause**, the stop's caption and a progress bar, the
  camera gliding between stops. Auto-play rests on each stop for its dwell.
  A stop in another board shows that board the way the app does, with the
  breadcrumb. A stop framing an arrow draws it in the accent colour and dims
  everything but the arrow and its ends; a stop with `focus=complete` dims
  what its frame does not hold whole, as in the app. The
  keys are the app's playback keys (<kbd>Space</kbd> / <kbd>→</kbd>,
  <kbd>←</kbd>, <kbd>p</kbd>, <kbd>t</kbd>, <kbd>Esc</kbd>); entering a
  level mid-tour parks it and going back up resumes it. Boards a tour stops
  in go into the page even when nothing links to them.
  ([#61](https://github.com/MisterGC/grafli/issues/61))
- **The skill teaches explanation maps of any subject.** A new reference,
  `references/explaining.md`, is what an agent reads when asked to help you
  understand, learn, explain or review a codebase, a system or a concept on
  a map: every level states its question and the evidence for its split,
  about nine parts a level, one-line labels with the explanation in the
  box's own `&doc`, one board per repo plus a bench board linking in,
  relationship kinds on the arrows, tours across levels, overlay files with
  their provenance, and marking a map stale. A `Q:` you leave on the map is
  answered on the map — by a deeper level, one line or a tour, never a
  paragraph. The skill's rule that boxes are identifiers now names the
  box's own `&doc` as a place for its explanation.
  ([#170](https://github.com/MisterGC/grafli/issues/170))
- **`!card`: a box with children keeps its node look.** A box that holds a
  note or box used to turn into a flat, square-cornered container with a
  small top-left heading, so a card with a title and a body couldn't be
  built. A `!card` box keeps its fill, border, rounded corners and a
  node-size title, centred at the top, while it owns its children — on the
  canvas, in `render` and in every export. Style mode <kbd>s</kbd>
  <kbd>e</kbd> sets it: Background row, plate / flat / card. A board using
  it is written `#!grafli v4`; older builds open it read-only.
  ([#203](https://github.com/MisterGC/grafli/issues/203))
- **`!ink`: label and icon ink follow a dark fill.** A coloured box's label
  always sat on a light plate in dark ink, and a plain note's text was
  always note blue while `%color` only tinted its icon. An `!ink` box drops
  the plate and draws its label and its fill or lead icon in the ink that
  reads on its fill; an `!ink` note draws its text in its `%color`.
  Coloured notes without `!ink` keep their blue text. Style mode
  <kbd>s</kbd> <kbd>e</kbd> sets it: Label ink row, plain / on fill. A
  board using it is written `#!grafli v4`; older builds open it read-only.
  ([#204](https://github.com/MisterGC/grafli/issues/204))
- **`!sans`: a proportional face for a box.** Box labels were always
  monospace, so size was the only hierarchy and every box read as code. An
  `!sans` box sets its label and doc line in Inter, an OFL face now bundled
  with grafli, on the canvas, in `grafli render` and in the exports; mono
  stays the default. Style mode <kbd>s</kbd> <kbd>t</kbd>, then
  <kbd>Tab</kbd> in the text grid toggles it. A board using it is written
  `#!grafli v4`; older builds open it read-only.
  ([#205](https://github.com/MisterGC/grafli/issues/205))
- **`!sans` on notes.** A note's text was handwritten or monospace; an
  `!sans` note sets it in Inter, on the canvas and in the PDF, PPTX and HTML
  exports. <kbd>Tab</kbd> in the text grid now cycles a note through
  handwritten, mono and sans. A PPTX slide names Inter on a `!sans` note's
  text instead of the theme font.
  ([#206](https://github.com/MisterGC/grafli/issues/206))
- **`!dashed` and `!dotted` box outlines.** Connectors had line patterns,
  boxes had none, so "later" or "optional" could not be drawn. A `!dashed`
  or `!dotted` box draws its outline in that pattern, on the canvas, in
  `grafli render` and in every export; a flat box or a container gets an
  outline in the pattern. Style mode <kbd>s</kbd> <kbd>e</kbd> sets it:
  Outline row, solid / dashed / dotted. A board using it is written
  `#!grafli v4`; older builds open it read-only.
  ([#207](https://github.com/MisterGC/grafli/issues/207))
- **Filled number markers, and `0`.** Number markers were outlined circles
  for 1–99 only. `*solid-3`, `*badge:solid-12` draw the number knocked out
  of a filled disc, and `*0` is a step zero, on the canvas, in
  `grafli render` and in every export. In the symbol grid
  <kbd>s</kbd> <kbd>i</kbd>, <kbd>0</kbd> types a zero and <kbd>f</kbd>
  fills the typed number. A board using either is written `#!grafli v4`;
  older builds open it read-only.
  ([#208](https://github.com/MisterGC/grafli/issues/208))
- **Connectors can pin the sides they leave and enter.** Connectors picked
  their sides from the geometry, so inputs could not be made to enter from
  the left and a U-turn needed helper boxes. `~from=right ~to=left` (top /
  right / bottom / left) pins them, for direct, spline and stair routing;
  `~from=right ~to=right` draws a U-turn. Style mode <kbd>s</kbd>
  <kbd>e</kbd> on a connector sets them: Leaves from and Enters at rows. A
  board using it is written `#!grafli v4`; older builds open it read-only.
  ([#209](https://github.com/MisterGC/grafli/issues/209))
- **Connectors can end in a dot.** Mapping diagrams join rows with
  dot-ended lines; grafli connectors ended in an arrowhead or nothing.
  `!dot` draws a filled dot on each end that would carry a head, so
  `a <-> b !dot` has a dot at both ends and `a -> b !dot` at one. Style mode
  <kbd>s</kbd> <kbd>e</kbd> on a connector sets it: the Ends row, Arrow or
  Dot. A board using it is written `#!grafli v4`; older builds open it
  read-only. ([#210](https://github.com/MisterGC/grafli/issues/210))
- **A box can carry a status label in every view.** A status such as
  "designed" or "open" only existed as an overlay category, invisible until
  <kbd>A</kbd>. `~status=open` (or `~status=open:%rose`) draws a small pill
  on the box's bottom edge on the canvas, in `grafli render` and in the
  exports. Style mode <kbd>s</kbd> <kbd>s</kbd> on a box types its text,
  then the colour grid picks its colour. A board using it is written
  `#!grafli v4`; older builds open it read-only.
  ([#211](https://github.com/MisterGC/grafli/issues/211))
- **Zoomed out, a `^left` container stays a band.** A board of stacked
  containers collapsed into grey tiles with centred titles, so it stopped
  reading as a stack. `^left` places a container's title top left at full
  zoom and, collapsed, keeps a strip of its children's colours with its
  title on the left edge, in the app and in `grafli render --lod`. Style
  mode <kbd>s</kbd> <kbd>e</kbd>'s Label row gains Left. A board using it
  is written `#!grafli v4`; older builds open it read-only.
  ([#212](https://github.com/MisterGC/grafli/issues/212))
- **One palette per map.** Changing what a colour means used to mean
  rewriting every board of a map. `<stem>-res/palette.json` names entries
  (a theme token or hex, and a label), a box, note or connector uses one as
  `%name`, and every board of the map resolves it the same way — in the
  app, `grafli render` and the exports; editing the file recolours the open
  board. Style mode <kbd>s</kbd> <kbd>c</kbd> lists the entries below the
  theme colours, and `grafli diagnose` knows the names and reports one that
  shadows a theme token. A board using one is written `#!grafli v4`; older
  builds open it read-only.
  ([#213](https://github.com/MisterGC/grafli/issues/213))
- **A legend drawn from the map's palette.** A map whose colours mean
  something needed a hand-made note to say what. <kbd>Shift</kbd>+<kbd>M</kbd>
  (or *Legend* in the side panel) shows a card with a swatch and label for
  each palette entry the board uses; while it is on, the SVG/PNG exports
  draw it below the board and PDF/PPTX diagram slides at their bottom.
  `grafli render --legend` and `grafli export --legend` do the same from the
  command line. Nothing in the `.grafli` changes.
  ([#214](https://github.com/MisterGC/grafli/issues/214))
- **A palette entry can carry a whole kind of box.** A board that shows
  kinds of things — tools, plugins, third-party parts — used to repeat the
  same tokens, such as `*lead:puzzle !dashed ~small`, on every box of a
  kind. An entry in the map's `palette.json` can now name an icon, a dashed
  or dotted outline, a bold label and a label size besides its colour, and
  `%plugin` gives a box all of them at once. A token written on the box
  still wins over its kind's, and the `.grafli` keeps only what is written
  on the box, so editing the entry changes every box of the kind. In style
  mode's colour grid (<kbd>s</kbd> <kbd>c</kbd>) a kind's swatch shows its
  icon and outline, and <kbd>1</kbd>–<kbd>9</kbd> apply the palette's first
  nine entries in one key.
  ([#301](https://github.com/MisterGC/grafli/issues/301))
- **A board can bring its own icons.** The built-in symbols are a fixed
  set of 31, so a board could not show a monitor, a browser, a phone or a
  gamepad. An SVG at `<stem>-res/icons/<name>.svg` is now `*name` on that
  board, in every placement (`*name`, `*lead:name`, `*badge:name`), drawn
  in the same ink as the built-in symbols on the canvas, in `grafli render`
  and in every export. The symbol grid (<kbd>s</kbd> <kbd>i</kbd>) lists
  the board's own icons after the built-in ones, and `grafli diagnose`
  reports a `*name` that is neither built in nor in the folder.
  ([#299](https://github.com/MisterGC/grafli/issues/299))
- **Overlays render outside the app.** An overlay file shown with
  <kbd>A</kbd> used to stay on screen: renders and decks came out plain, so
  a review could not see status or coverage. While one is on, the SVG/PNG
  exports draw the board on the overlay's canvas with its legend card below,
  and PDF/PPTX diagram slides carry it with the card beside the diagram.
  `grafli render --overlay <name>` and `grafli export --overlay <name>` do
  the same from the command line.
  ([#215](https://github.com/MisterGC/grafli/issues/215))
- **`grafli diagnose` checks overlay files.** A malformed overlay file or an
  entry whose id is no box, note or connector on the board used to go
  unnoticed until the overlay was missing from the <kbd>A</kbd> cycle or
  coloured less than expected. `diagnose` now warns about both —
  `bad-overlay` names what does not parse, `overlay-unknown-id` names the
  entry and the nearest id on the board.
  ([#216](https://github.com/MisterGC/grafli/issues/216))
- **Code refs resolve against the board's `# source:` repo.** A map of
  another repo needed `@../../repo/src/x.py:3` refs that widened notes and
  broke when folders moved. A board whose comment says
  `# source: <repo> @ <rev>` now resolves a relative `@src/x.py:3` against
  that repo: clicking it in a code note or an overlay legend opens the file
  there, and `grafli diagnose` looks for it there. Renders and exports draw
  the ref as written. Boards without the comment resolve as before.
  ([#217](https://github.com/MisterGC/grafli/issues/217))
- **A board says when its source repo moved on.** A map's `@path:line` refs
  are true at the revision they were read at; once the repo moved on they
  opened wrong lines or missing files without a word. When the board's
  `# source: <repo> @ <rev>` names a revision the repo's `HEAD` is not at,
  `grafli diagnose` warns (`stale-source`: "refs read at a1b2c3d, repo is at
  …") and the app shows the same notice when the board opens. A comment
  without `@ <rev>` is not checked.
  ([#188](https://github.com/MisterGC/grafli/issues/188))
- **A worked explanation map ships in `examples/`.**
  `examples/navigation-map.grafli` maps grafli's own path from Return on a
  box to the board behind it in three levels — the parts, the dispatch, the
  algorithm with its source refs — with box docs, deep links, a tour across
  the levels with path stops, and a Tests overlay that
  `examples/navigation-map-overlay.py` regenerates.
  ([#171](https://github.com/MisterGC/grafli/issues/171))
- **A slide-grade explanation map ships in `examples/`.**
  `examples/layers-map.grafli` explains grafli's own layers — format, view,
  exports — problem-first as a stack of layers, with doc lines, status
  labels, one palette and its legend, a Tests overlay that
  `examples/layers-map-overlay.py` regenerates, and two slide-grade levels.
  Its entry tour exports as a deck with a headline on every stop:
  `grafli export examples/layers-map.grafli deck.pdf --legend`.
  ([#222](https://github.com/MisterGC/grafli/issues/222))
- **Worked examples of a matrix and a mirror.**
  `examples/outputs-matrix.grafli` places every way a board leaves the
  file on two axes — who can change it while it is shown, how much of the
  map it carries; `examples/save-reload-mirror.grafli` sets reloading and
  saving side by side, the same step at the same height, so the one step
  only saving has shows as a gap.
  ([#261](https://github.com/MisterGC/grafli/issues/261))
- **Round boxes for start and end states, terminators and bubbles.** A
  box with `!round` draws as a circle when it is square and as a pill
  otherwise, on the canvas, in `grafli render` and in every export, and
  arrows end on its curve instead of at its corners. Until now a state
  machine's start state was a box labelled "●". A round box with no label
  keeps the size it is given, so `@ box start "" 0,0 24x24 %primary !round` is
  a small dot. In style mode, <kbd>s</kbd> <kbd>r</kbd> makes the selected
  boxes round, and pressing <kbd>r</kbd> again makes them square-cornered.
  A board using it is written `#!grafli v4`; older builds open it
  read-only.
  ([#307](https://github.com/MisterGC/grafli/issues/307))
- **grafli at a glance: how to work with grafli and your agent, and every
  key by mode, on one page.** It draws both ways of working with a Claude
  Code session: at your desk, where the session edits the file and works
  the `T:` and `Q:` notes you leave on the board, and in a meeting, where
  you connect it to `grafli serve` and ask it with <kbd>:</kbd> or
  <kbd>a</kbd>, take back its edit with <kbd>Shift</kbd>+<kbd>U</kbd> and
  let it leave. Below that, every key of the app grouped by mode, with
  Select in the middle and a key to each mode, and the browser tab's keys
  by the link they come with (watch, edit, present). The website links it
  as *At a glance*; in the app, **grafli at a glance ↗** in the
  <kbd>F1</kbd> help opens it in your browser, offline. The <kbd>F1</kbd>
  help and the page take their keys from the same table, and the <kbd>F1</kbd>
  help gained a *Browser Tab* tab with the tab's keys.
  ([#324](https://github.com/MisterGC/grafli/issues/324))

### Changed
- **Software diagrams from the skill draw only the arrows their question
  asks for, and their icons say what kind of thing a box is.** The skill
  told agents to leave symbols off software diagrams and never said which
  relations become arrows, so boards either drew every relation or left
  out the ones that mattered. Each recipe (architecture, state machine,
  behavioral, design) now says which relations are its arrows; a relation
  the question does not ask about goes into the doc line under its box.
  An architecture board takes each kind of thing (a process of yours, a
  browser tab, a tool that is not yours, a file) from the map's palette
  with its colour, icon and outline, titles its layers as headings, and
  shows the key with `grafli render --legend`. The new
  `examples/live-session.grafli` is drawn this way: grafli's live session,
  where every edit, a tab's or the agent's, lands through one merge.
  Sketchnotes and infographics keep their own symbol rules.
  ([#308](https://github.com/MisterGC/grafli/issues/308))
- **A coloured box draws its label on the fill where it reads there.**
  Every filled box drew its label on a lighter plate inside the fill, so
  a coloured box read as a box inside a box. The plate now shows only
  where the board ink on the fill falls below WCAG AA: 4.5:1, or 3:1 for
  a label of 24 px, or 18.66 px bold. In both themes `%clay`, `%teal`,
  `%soft` and `%highlight` draw their labels straight on the fill, while a
  dark fill such as `%primary` keeps the plate. For this the light theme's
  `%clay` is lighter (`#C56C54` → `#D08976`) and so is its `%teal`
  (`#3E9B92` → `#44AAA0`), so a board using them looks a shade paler. A
  coloured box inside another one is judged against what it shows on. A
  box label over an image, coloured or plain, sits on a near-opaque plate,
  so CPU, RAM and Storage labels on a motherboard picture read whatever
  the picture shows under them. `grafli render` draws it the same way.
  ([#300](https://github.com/MisterGC/grafli/issues/300),
  [#325](https://github.com/MisterGC/grafli/issues/325))
- **Arrow labels move into free space.** A label sat at the middle of its
  arrow even where that put it on a box, on its own end box or on another
  arrow's label, so a fan-out or two crossing arrows read as a mess. A
  label that has room at its middle stays there; one that has none slides
  along its own arrow to the nearest free spot, and sets beside the line
  only when the arrow has no room on it. It keeps off every box, note and
  image except the containers its arrow runs inside, and off its own end
  boxes by an arrowhead's length, so the head stays in sight. A label you
  offset with `@dx,dy` stays where you put it, and the others keep off it.
  `grafli render` places labels the same way, and `grafli diagnose` now
  checks each label where it is drawn against every box, not only against
  its two ends at the middle; `arrow-label-crowded` is left for a label
  with no free spot or one offset onto a box.
  ([#303](https://github.com/MisterGC/grafli/issues/303))
- **Right-angle arrows out of one side of a box keep apart, and a pinned
  one goes round boxes.** Several `!ortho` arrows leaving the same side
  used to turn on the same line, so they ran on top of each other until
  they split, and two of them could swap places and cross. Each now turns
  on its own line, 14 px from the next: the arrow starting furthest out
  turns nearest the box, so none crosses another, and each starts at the
  point along the side that matches where its target lies. An `!ortho`
  arrow with `~from=` or `~to=` that would cross a box — say
  `~from=left ~to=bottom` with a box between its ends — now takes the
  shortest right-angle way round, turning in the middle of the gaps
  between boxes; it goes round the outside of everything only when there
  is no shorter way through. `grafli render` draws both the same.
  ([#306](https://github.com/MisterGC/grafli/issues/306))
- **A container reads as a container.** A box that holds other boxes and
  has no colour used to draw no fill and no border, with a title smaller
  than the labels inside it, so it read as a loose caption and an arrow
  into it ended in empty space. It now draws a quiet plate a shade darker
  than the canvas, each level inside a shade deeper, with an outline where
  arrows end. Its title is bold and larger than its children's labels,
  stepping down by level: 16 pt for a top-level container, 15 pt one level
  in, 14 pt from there on, against 13 pt for a box label. Where a label
  inside reaches that size — a fourth level of containers, or a child set
  `~large` — the title takes a point more, so it stays above every label
  it holds. A size set with `~size` still wins. This holds on the canvas, in `grafli render`, in
  `grafli export-html` and in the live tab.
  ([#294](https://github.com/MisterGC/grafli/issues/294))
- **`grafli layout` draws the arrows it places at right angles, and around
  the layer between.** After a run, every arrow between two boxes the
  layout placed that had no routing gets `!ortho`, so a laid-out board
  reads like a wiring diagram instead of a fan of slanted lines. A stair
  that no turn can keep clear of the boxes in its way — an arrow that
  skips a layer, with a box of that layer right under it — now steps
  around them: it turns in the gap before the layer, runs beside its
  boxes and turns back in the gap after. This holds for every `!ortho`
  arrow, in the app, in `grafli render` and in the exports; before, such
  a stair ran straight through the box. A new `!straight` flag keeps an
  arrow a direct line across layout runs; a board using it is written
  `#!grafli v4`. `=` in the app moves boxes as before and leaves the
  arrows' routing alone.
  ([#284](https://github.com/MisterGC/grafli/issues/284))
- **`examples/layers-map.grafli` is drawn as layered dependencies.** Its
  top board was three bands of three boxes and two arrows. It now opens
  with a claim, every arrow points at what a part depends on and names
  what it reads or draws, and the one call that points up the stack is
  drawn in rose. The map palette's doc moved into the vault's, and the
  status labels stay on the two levels.
  ([#261](https://github.com/MisterGC/grafli/issues/261))
- **A render reads in the order a hand-made sketch does.** Compared with a
  sketch of the same board, every box outline and line weighed as much as
  the one box the board is about. A box with no colour is now a light
  plate with a quiet outline, so a filled box stands out against it
  (a `!dashed` / `!dotted` outline keeps the full ink); connectors draw
  in an ink quieter than the box labels they join; arrow labels are set
  in Inter in a muted ink, and a label that opens with a cardinality —
  `"1"`, `"N"`, `"N:N included in"`, `"0..1 owner"` — sets it bold in
  the full ink. On a routed connector the label sits on its longest
  straight run instead of on a short jog of the stair. `grafli layout`
  (and `=` in the app) widens the gap between two layers to hold the
  labels of the arrows between them, so a label no longer lands on a box.
  `examples/source-and-builds.grafli` is the public board the renders
  were compared on.
  ([#260](https://github.com/MisterGC/grafli/issues/260))
- **Zoomed out, a container's title is sized by its level, not its area.**
  A collapsed container's headline grew with its tile, so the biggest
  container was the loudest text. Tiles at the same nesting level now
  share one title size — 20 px for top-level containers, 16 px one level
  in, 13 px deeper — shrunk together only when one of them can't fit it.
  The "N nodes" count under the title is gone, from cluster hulls too.
  ([#258](https://github.com/MisterGC/grafli/issues/258))
- **The skill draws relations first, then boxes, then an encoding.** The
  authoring loop in `SKILL.md` starts with the claim — what the picture
  shows that the text beside it doesn't — then the edges with their kind
  and cardinality, then only the boxes those edges need (a thing with no
  edge goes into a list note unless an encoding places it, like an item
  on a matrix's axes; at most 9 units per view), then an encoding
  from a catalogue in `references/design.md`: matrix on two axes, layered
  dependencies, containment, mirror, proportional strip, before / after
  and sequence, each with the question it answers and an example. The
  references no longer say grafli has no auto-layout.
  ([#255](https://github.com/MisterGC/grafli/issues/255))
- **A map's tour exports as slides.** The skill's
  `references/presenting.md` teaches framing each stop with a bookmark
  instead of sizing containers, the legibility arithmetic (a default note
  stays at 11 pt or more in a frame up to about 1,060 × 500 px) and a
  claim headline per stop, with an example tour of grafli's pipeline that
  passes `export --check`.
  ([#221](https://github.com/MisterGC/grafli/issues/221))
- **Explanation maps read like slides.** The skill's
  `references/explaining.md` teaches a claim headline per board, three
  visual weights (emphasis / normal / muted), quiet evidence, numbered
  paths (`*lead:solid-1`), category bars with connectors in the same
  palette colour, status labels (`~status=`) and cards (`!card`), each
  with its GUI path, and shows them on a slide-grade example level of
  grafli's own parser.
  ([#220](https://github.com/MisterGC/grafli/issues/220))
- **Explanation maps open with the problem and its layers.** The skill's
  `references/explaining.md` says the top board of a map states the
  problem, the shape of the answer and the layers of the problem, drawn
  as stacked full-width containers (`%layer ^left`) that zoomed out stay a
  stack of named bands. One concrete case is shown on every layer and
  marked as an example, not the scope; mechanisms go one level down. A
  layered example of grafli's own architecture shows it.
  ([#199](https://github.com/MisterGC/grafli/issues/199))
- **Explanation maps rest in one colour per layer.** The skill's
  `references/explaining.md` teaches a resting scheme: one map palette
  entry per layer of the subject, the same on every board, part boxes
  filled with their layer's colour (or, inside a layer container, `!flat`
  so the container shows through lighter), label and doc line as one block
  at the top (`^topcenter`), with the GUI path for each step. Overlays draw
  over it; plain boards keep outlines. `examples/navigation-map.grafli`
  now colours its three levels by layer.
  ([#197](https://github.com/MisterGC/grafli/issues/197))
- **`grafli export --check` says what overloads a slide.** An
  `[overloaded]` finding names each note under the 11 pt legibility floor,
  its size in pt at that slide's frame and the floor — e.g.
  `note 'evidence' at 2.2 pt (floor 11 pt)` — instead of only the slide
  number; `--json` lists them under the slide's `elements`, and the export
  warning and the app's export toast name them too. `--check --all-flows`
  checks every flow of a board in one run (`--json` then emits one report
  per flow). ([#193](https://github.com/MisterGC/grafli/issues/193))
- **`grafli diagnose` fails a board whose links or code refs lead nowhere.**
  A `&graph` sub-board or `&link:<path>.grafli` that does not exist, or whose
  `#<id>` is no bookmark, element or connector in it, is an error
  (`dangling-board-link`). So is a `code:` note's `@path:line` whose file
  does not exist or has no such line (`dangling-code-ref`); it used to be an
  info, and a line was never checked. Refs resolve as a click in the app
  opens them — `~` expanded, a relative path from the `# source:` repo, else
  the board's folder — so `~` paths no longer give false findings, and only
  refs the app makes clickable are checked. The example boards' code refs
  now point into a small stub tree, `examples/code/`.
  ([#218](https://github.com/MisterGC/grafli/issues/218))
- **A sub-board's miniature fills the whole box.** It used to sit small
  below the label; now it is fitted to the box edge to edge, and the label
  and the sub-board icon ride on a band across the top of the box, in the
  box's own fill, so they stay readable over it. Exports still leave the
  miniature out, and a board without sub-boards renders as before.
  ([#198](https://github.com/MisterGC/grafli/issues/198))
- **A box's doc line shows in every export, not only on the canvas.** A
  `&doc` box's first sentence now shows in the PDF and PPTX slides, the
  HTML page and the SVG and PNG exports, as it does in `grafli render`. A
  slide judges the line at its own scale, as the canvas does at its zoom:
  a slide whose frame makes the line too small to read leaves it out.
  Bookmark thumbnails still draw the box without it, and a board without
  box docs exports as before.
  ([#202](https://github.com/MisterGC/grafli/issues/202))
- **Every keypress either acts or explains itself.** Roughly forty keys used
  to do nothing at all when the selection, the board or the clipboard didn't
  suit them — no message, no clue. They now either do the obvious thing
  (<kbd>h</kbd><kbd>j</kbd><kbd>k</kbd><kbd>l</kbd> moves an image like any
  other element) or say what's missing ("Only boxes resize with hjkl",
  "Nothing selected to copy", "No connectors to analyse"). A refused key no
  longer pushes an undo step or marks the board dirty, an empty yank keeps
  the previous copy, pasting an image on an untitled board asks where to
  save, and a failed save, re-read or editor launch reports itself instead
  of passing unnoticed.
  ([#154](https://github.com/MisterGC/grafli/issues/154))
- **The <kbd>A</kbd> heatmap is called Connectivity and counts graph arrows
  only.** Its legend said "COMPLEXITY" while it coloured boxes by the arrow
  ends touching them; legend and help now say Connectivity, and arrows to
  or from a note or image (annotation arrows) no longer heat a box. A board
  whose only arrows are annotations has nothing to analyse. The count now sits
  behind a provider the renderer reads, so other heat sources can plug in.
  ([#159](https://github.com/MisterGC/grafli/issues/159))
- **Adding an image to an untitled board asks for a save location instead
  of turning you away.** Dropping an image file or placing an <kbd>i</kbd>
  mockup used to dead-end in a "Save the board first" toast, discarding the
  drop. The save dialog now opens right there; once the board has a path
  the image lands where it was dropped or clicked, with the vault anchored
  next to the new file. Cancelling the dialog cancels the add quietly.
  ([#152](https://github.com/MisterGC/grafli/issues/152))

### Fixed
- **A pinned arrow between stacked layers runs through the gap when
  zoomed out.** An arrow such as `@ arrow canvas3d -> world !ortho
  ~from=left ~to=left`, between boxes in two neighbouring layer
  containers, moves onto the two containers when they fold zoomed out.
  It kept its pins on the containers' left sides there, which are the
  board's edge, so it ran down that edge instead of through the gap
  between the layers. Zoomed out, an end that has moved to a container
  is no longer pinned. At full zoom the pins hold as before.
  ([#326](https://github.com/MisterGC/grafli/issues/326))
- **A right-angle arrow that skips a layer crosses it where it is empty.**
  On a board of stacked layer containers, an `!ortho` arrow from a box in
  one layer to the box straight below it two layers down treated the
  layer in between as one solid block. It went out to the board's edge,
  down past the layer and back in. It now runs straight down through the
  layer's empty space, drawn behind it, and steps round only the boxes
  inside it. Zoomed out, a layer folded into a tile is still solid.
  ([#326](https://github.com/MisterGC/grafli/issues/326))
- **A small image shows its picture at 100%.** An image under 32 px on
  a side, such as a 30x30 SVG icon, drew the zoomed-out stand-in — a
  grey plate with an "SVG" tag — even at 100% zoom, on the canvas, in
  `grafli render` and in the live tab. An image now keeps its picture
  until it is drawn at less than half its own size; a big image still
  swaps for the stand-in at 32 px on screen when zoomed far out.
  ([#327](https://github.com/MisterGC/grafli/issues/327))
- **Number markers read at board zoom.** On a 200x70 box at 100% zoom
  `*badge:1` drew a ring with a digit about 4 px tall, which read as an
  empty circle, and `*1` drew a digit about 10 px tall above the label.
  The digits of a number marker now stand at least as tall as the label's
  capitals, in the corner badge, as a lead icon and filling the box: a
  number badge grows to fit them, and a bare `*<n>` on a box too short to
  hold a readable number above its caption sits left of the label
  instead. A `*badge:<n>` on a note grows the same way to its text.
  Symbol badges such as `*badge:star` keep their size.
  ([#305](https://github.com/MisterGC/grafli/issues/305))
- **`%subtle` is a quiet grey.** A `%subtle` box used to be filled dark
  grey, darker than `%muted`, so a box meant to sit in the background
  was the loudest thing on the board. It now sits between `%muted` and
  an unfilled box — quieter than `%muted`, a shade off an unfilled box —
  in the light and the dark theme, on the canvas and in `grafli render`. `grafli diagnose` now suggests
  `%primary`, not `%subtle`, for an unknown `%black` or `%dark`.
  ([#309](https://github.com/MisterGC/grafli/issues/309))
- **`grafli layout` keeps the container margin around a container's
  children.** A container the layout grew could end up only 10 to 15 px
  below or beside its children, because its new size was rounded to the
  nearest 20 px step instead of up. It now always leaves 20 px at the
  sides and bottom and starts the children 40 px below the title, 60 px
  for a `~large` one — a title size given in points such as `~23` or
  `~18` counts as large too. A single child wider than its container
  starts at the margin instead of over the edge, and a picture inside a
  container moves along with it. `grafli inspect` reports the same top
  margin, and `=` in the app no longer rounds into the margin either.
  ([#304](https://github.com/MisterGC/grafli/issues/304))
- **A box three or more containers deep shows its label.** Such a box
  used to draw over its own label and showed up as a blank coloured
  plate. Its label now draws above it at any depth, on the canvas, in
  `grafli render` and in the exports.
  ([#293](https://github.com/MisterGC/grafli/issues/293))
- **The skill's code-map example draws the relations between its
  layers.** The top board in `references/explaining.md` used to list its
  parts with no arrow between them, so `grafli diagnose` read it as a list
  (`unrelated-board`) — and agents copy that example. Its arrows now name
  what crosses from layer to layer (`call: export`, `call: load_board`,
  `data: Board`, `call: serialize`), and it passes
  `grafli diagnose --strict`.
  ([#285](https://github.com/MisterGC/grafli/issues/285))
- **An arrow into a box inside a container draws unbroken across the
  container's title strip.** The title strip used to sit above every arrow,
  so an arrow faded out right where it entered the container. An arrow now
  draws above every container that holds one of its ends, title strip
  included, and behind any container it only passes — on the canvas, in
  `grafli render` and in the HTML, PDF and PPTX exports.
  ([#283](https://github.com/MisterGC/grafli/issues/283))
- **A box that holds other items keeps its doc line.** A `&doc` container,
  a `!card` with children and a box holding only a note now draw their
  doc's first sentence under the title — on the canvas, in `grafli render`
  and in the PDF and PPTX slides. Boxes without `&doc` are
  unchanged. ([#252](https://github.com/MisterGC/grafli/issues/252))
- **A corner badge on a box with an attachment draws whole.** The badge
  steps aside for the attachment glyph, but the label plate did not, so
  with a doc line or a top label the plate covered a quarter of the badge.
  The label now stays clear of it; boxes without an attachment are
  unchanged. ([#220](https://github.com/MisterGC/grafli/issues/220))
- **An `!ink` note keeps its colour in the PDF and PPTX exports.** Slides
  set note text as native text in board ink, so an `!ink` note lost its
  `%color` there. Its text now prints in that colour; notes without `!ink`
  export as before.
  ([#206](https://github.com/MisterGC/grafli/issues/206))
- **`grafli render` draws sub-board miniatures and box doc lines.** A
  headless render looked up the board's file on a window it never has, so
  a `&graph` box showed no miniature and a `&doc` box no first sentence.
  The render now shows both wherever the app shows them at that zoom;
  `--lod` keeps its zoomed-out look, and the exports leave miniatures out.
  ([#190](https://github.com/MisterGC/grafli/issues/190))
- **A container with a lead icon keeps its label and icon top-left.** A
  `*lead:` icon on a container — or on any box with `^topleft` or
  `^topcenter` — put the icon and label at mid-height, across the children,
  ignoring the anchor. Both now sit at the top, the icon centred on the
  label's first line; boxes without a top anchor are unchanged.
  ([#201](https://github.com/MisterGC/grafli/issues/201))
- **The SVG export no longer shifts a board out of its picture.** A board
  whose content did not start at the origin was painted offset by its own
  top-left corner inside the SVG's viewBox, cropping it; `grafli render
  out.svg` and Ctrl+E now draw it where it lies.
  ([#169](https://github.com/MisterGC/grafli/issues/169))
- **An older grafli no longer rewrites a newer board.** A board whose
  `#!grafli vN` header is newer than the running build now opens read-only,
  with a toast naming the version and `[read-only]` in the window title:
  autosave, save, the open-time migration, `grafli fmt` and
  `grafli diagnose --fix` all leave the file as it is. Before, a `v3` header
  got a `v2` header written above it. Independently, a save no longer drops
  what it does not understand: unknown flow step segments (`bm:3:zoom=x`),
  unknown `~key=` flow markers (which used to turn into step refs) and a
  `# annotation` behind an attachment now survive byte for byte.
  ([#158](https://github.com/MisterGC/grafli/issues/158))
- **A self-connector draws a loop instead of nothing.** `@ arrow a -> a`
  resolved both of its ends to the element's centre, so it rendered as a
  zero-length line — invisible, while still counting in the graph stats and
  the complexity heatmap. It now loops out over one of the element's corners,
  carrying its arrowhead and label; the corner is the one whose two sides
  carry the fewest other connectors, and a second loop takes the next corner.
  `grafli render` draws the loop on the same corner as the app. Boxes, notes,
  and images all loop.
  ([#139](https://github.com/MisterGC/grafli/issues/139))
- **Parallel connectors between the same pair fan apart.** Two arrows between
  one pair had identical geometry, so the second drew on top of the first and
  its label landed on the first's. They now bow aside from the straight run,
  one slot each, in the order they appear in the file — including the case of
  a merged `a -> b` / `b -> a` pair plus a third arrow between the same two
  nodes, whichever way the third one runs: a second `b -> a` used to merge
  the `a -> b` arrow a second time, drawing it twice with the third arrow's
  label on it. Each bowed arrow breaks round its own label, the two-line label of
  a merged pair included, instead of running on underneath it, and
  `grafli render` draws the fan the app draws. A pair carrying a single
  connector is drawn exactly as before.
  ([#140](https://github.com/MisterGC/grafli/issues/140))
- **Connector endpoints stay out of the corners.** A direct connector took
  whichever edge the centre-to-centre ray crossed first, so a near-diagonal
  relation left and arrived within a few pixels of a corner and read as a
  corner-to-corner connection; two elements whose ranges merely grazed each
  other got a straight segment squeezed into that sliver, hugging one corner
  of each. An endpoint now sits in the middle half of its side, on the side
  that faces the other element, and the straight segment is reserved for a
  shared range that covers at least one of the two centres. A connector whose
  ray already left centrally is drawn exactly as before, and crowded-side
  spreading, fanning, self-loops and the `!spline` / `!ortho` routings all
  build on the corrected positions.
  ([#156](https://github.com/MisterGC/grafli/issues/156))
- **Malformed-line warnings name the full grammar.** The `@ box` demotion
  message stopped at `[%color] [~size]`, so a line rejected for putting a
  legal token like `^topleft` or `!flat` in the wrong slot pointed the
  author at a typo that wasn't there. All four directive warnings (`box`,
  `note`, `arrow`, `image`) now spell out every accepted token in the order
  the parser requires, and say that the order is load-bearing.
  ([#145](https://github.com/MisterGC/grafli/issues/145))

## [0.10.0] - 2026-08-15

### Added
- **SVG images, dropped in and live.** Images used to be raster-only and could
  only arrive by clipboard paste. Any image file — `.svg` or raster — can now
  be dragged onto the canvas, and an SVG renders from its file at paint time,
  so it stays sharp at every zoom and in exports. A dropped file that already
  lives under the board's directory tree is referenced in place by its
  relative path; a file from outside is copied into the `<stem>-res/` vault,
  as pasted images always were. Referenced image files are watched: edit the
  SVG in your editor, save, and the element refreshes on the board — the
  selection and the rest of the scene are untouched. An edit that changes
  the file's aspect ratio refits the element to the new proportions inside
  its previous footprint, so the art never renders distorted. A newly placed image is
  fitted into 320×240, with vectors normalized up or down and rasters only
  ever scaled down. ([#146](https://github.com/MisterGC/grafli/issues/146))
- **Image frames follow the file type, and an image opens in its system app.**
  The subtle border every image used to get stays the default for raster
  (a paper-white screenshot needs the delineation) but is gone for `.svg` —
  transparent vector art sits directly on the canvas, no stray rectangle
  inside a colored parent box. `!frame` / `!noframe` on the `@ image` line
  override it, and <kbd>s</kbd> <kbd>e</kbd> on an image now opens the
  appearance overlay with that toggle — closing the one gap #144 left.
  ([#147](https://github.com/MisterGC/grafli/issues/147))
- **Create an SVG mockup in place — <kbd>i</kbd>, click, draw.**
  "This UI needs a mockup, very doable with SVG" no longer starts in
  another app: <kbd>i</kbd> completes the n / t / i creation family, and a
  click writes a starter `.svg` into the vault, adds the element, and opens
  it in the system app (Inkscape, say) — every save flows back onto the
  board via the live reload. The starter is a recognizable **SVG · TODO**
  placeholder in one deletable group that carries the active theme's colour
  palette as eyedrop-ready swatches, so a mockup fits the board it lands
  on — and <kbd>Shift</kbd>+click can place a whole screen's worth of
  mockups to draw one by one without the board filling with anonymous
  empty boxes.
  ([#149](https://github.com/MisterGC/grafli/issues/149))
- **Images simplify at low zoom.** Below ~32 on-screen pixels an image
  paints a generic indicator — muted plate, picture glyph, an *SVG* tag for
  vector sources — instead of shrunken artwork, so a zoomed-out board reads
  as structure rather than noise (and complex SVGs stop re-rendering at
  thumbnail size while you pan). Purely a function of the zoom: geometry,
  connectors, and exports are untouched.
  ([#150](https://github.com/MisterGC/grafli/issues/150))
- **Editing an image means editing its file, and attachment badges show
  their kind.** <kbd>e</kbd> (or double-click) on an image opens its file in
  whatever the OS associates with it — Inkscape for `.svg`, say — the same
  gesture that edits a box's label or a note's text, and paired with the
  live reload that is the edit loop. <kbd>Enter</kbd> stays attachments
  only, identical for box, note and image. The top-right indicator now
  tells the kinds apart: a chain for an external link, a page for a
  markdown doc, a node pair for a sub-board — and a bare `&doc`, which
  used to show nothing, gets its badge too.
  ([#148](https://github.com/MisterGC/grafli/issues/148))
- **One appearance overlay for every element — <kbd>s</kbd> then <kbd>e</kbd>.**
  A box's background (plate or flat) and label position (center, top-left,
  top-center) had no keys at all: `!flat` and `^anchor` have always parsed and
  serialized, but the only way to set them was editing the file. They are now a
  two-row overlay, the same panel connectors already use. A **flat** box with a
  **top-left** label is the look a container gets for free, which is how you
  draw a layer band that has no children in it.
  ([#144](https://github.com/MisterGC/grafli/issues/144))

### Changed
- Requires `textli-editor >= 0.8.0`.
- **The style keys mean the same thing for every element type.**
  <kbd>s</kbd> <kbd>e</kbd> is appearance, <kbd>s</kbd> <kbd>c</kbd> is colour,
  <kbd>s</kbd> <kbd>t</kbd> is text, <kbd>s</kbd> <kbd>i</kbd> is symbols —
  whatever is selected. Two consequences worth knowing:
  **<kbd>s</kbd> <kbd>c</kbd> on a connector** used to open the whole
  appearance panel and now opens the colour grid; that panel moved to
  <kbd>s</kbd> <kbd>e</kbd>. **<kbd>s</kbd> <kbd>c</kbd> on a note** used to
  offer the plate toggle and now opens the colour grid too — so a note's colour
  is reachable for the first time, and its plate toggle moved to
  <kbd>s</kbd> <kbd>e</kbd>. Nothing became unreachable, and no file changed
  meaning. ([#144](https://github.com/MisterGC/grafli/issues/144))

### Fixed
- **Connectors with an image endpoint actually render.** Alt-drag and
  connect mode have always accepted images and wrote the `@ arrow` line to
  the file — but the renderer silently dropped any connector touching an
  image, so nothing appeared on the canvas. They now draw exactly as
  documented: annotation-thin by default, promotable to a graph edge via
  the connector kind. ([#150](https://github.com/MisterGC/grafli/issues/150))

## [0.9.0] - 2026-07-29

### Added
- **Connector routing.** Connectors are no longer always a straight line:
  `!spline` curves out of each endpoint along its side normal, and `!ortho`
  draws a right-angle stair with eased corners. `direct` stays the default, so
  every existing board renders unchanged. Routing is its own attribute rather
  than a line pattern, so `!dashed !ortho` is a dashed stair. Pick it from the
  connector overlay (<kbd>s</kbd> then <kbd>c</kbd>) or cycle it with
  <kbd>s</kbd> then <kbd>r</kbd>.
  Anchors are derived, never authored — a routed connector leaves the same box
  side a direct one would, and several connectors sharing a side are spread
  along it automatically, so nothing about the layout is stored in the file and
  a headless render matches the app exactly. A stair also slides its turn clear
  of boxes standing in the gap, but never detours around them — the route stays
  inside the span between its two ends, so moving a box shifts a stair
  predictably instead of rerouting it. A connector that still cuts across the
  board stays a layout decision, with `grafli diagnose` as the place to catch
  it.
  ([#138](https://github.com/MisterGC/grafli/issues/138),
  [#142](https://github.com/MisterGC/grafli/issues/142))

### Changed
- **Crowded connectors no longer attach at the same point.** Where several
  connectors met a box close together — a hub node, a fan-out — they piled into
  one spot and their arrowheads became a knot. Each connector still attaches
  where its own centre-to-centre ray leaves the box, and is nudged along that
  side only when a neighbour comes too close, in the order the targets imply,
  so they separate without swapping places and crossing. A board with room to
  breathe is unchanged. Routed connectors take part in the same allocation and
  are additionally held near the middle of their side: unlike a direct line,
  which simply continues its ray, a routed one leaves perpendicular and needs
  room to turn.

### Fixed
- **Overlay panels lost their text on the dark theme.** Overlay cards invert
  against the board — a dark card on the light theme, a paper one on the dark
  theme — but their text was still the near-white that only ever suited the
  dark card, so it dropped to ~1.1:1 and vanished. Affected the flow playback
  caption (title and description), the status toast, the jump prompt, and all
  four style-mode pickers plus the connector overlay. The tiers now come from
  `theme.overlay_ink()`, which reads the card's own counterpart ink, so the
  title > body > hint hierarchy survives the inversion.
- **A markdown note opened after a theme switch kept the old theme's paper.**
  Switching grafli from dark to light and then opening an attached note gave
  the editor light ink on dark-theme paper. The cause was in textli, whose
  grain tiles were cached without regard to the page colour; `textli-editor`
  is now floored at 0.7.1, which carries the fix
  ([textli#49](https://github.com/MisterGC/textli/issues/49)).

## [0.8.0] - 2026-07-26

A dark counterpart to the warm paper theme — derived from the light palette's
measured relationships rather than picked by eye, so a board carries the same
emphasis whichever ground it sits on — plus a caption fix that keeps a flow
readable from the back of the room.

### Added
- **Dark theme.** A counterpart to the warm paper light theme rather than an
  inversion: the same semantic roles and contrast relationships on a low-key
  ground (`#1E1C19`), with the light theme's paper colour as its ink. Toggle
  with the sun/moon button next to the tools button or
  <kbd>⌘</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd>; the switch applies live and is
  remembered across restarts. `%color` tokens are semantic and re-resolve per
  theme, so a board authored on one reads correctly on the other, while a
  literal `#hex` is kept exactly as written. Each token keeps its *contrast
  against its own canvas* — `%highlight` stays a quiet tint in both, `%primary`
  stays the loud one — and anything drawn on a fill takes its ink from that
  fill, so a chip label can't keep a light ink after the ground moves under it.
  ([#137](https://github.com/MisterGC/grafli/issues/137))
- **`grafli render --theme light|dark`.** Headless renders don't follow the
  app's theme, so a given file and flags always produce the same image.
  ([#137](https://github.com/MisterGC/grafli/issues/137))

### Changed
- Colour values moved out of `grafli.constants` into a new `grafli.theme`
  module that holds both palettes and swaps them at runtime. `constants` keeps
  the theme-independent vocabulary (token names, sizes, fonts).
- Requires `textli-editor >= 0.6`, and the board's theme is handed to it: the
  zen and inline Markdown editors open on the same ground as the canvas and
  restyle in place when it changes, instead of flashing a bright page over a
  dark board.

### Fixed
- Flow captions scale with the stage instead of sitting at a fixed 11pt
  (floored at 11, capped at 28), so a presented flow stays legible on a large
  window or an <kbd>F5</kbd> fullscreen projector.
  ([#134](https://github.com/MisterGC/grafli/issues/134))

## [0.7.0] - 2026-07-17

Sharper tools for the agent authoring loop: diagnostics that say what is
wrong instead of failing quietly, a `--fix` that does the mechanical part
so the judgment calls stay with the author, and a CLI you can gate on.

### Added
- **`grafli diagnose --fix`.** Applies the fixes that need no layout
  judgment — clamp a child back inside its parent, grow a cramped
  container, widen a truncated box, swap a mistyped `%color` / `*icon`
  for the suggested token — and rewrites the file; `--dry-run` prints the
  plan instead. Fixes iterate to a fixpoint, so a cascade (widening a box
  pushes it outside its parent) settles in one run. Findings that need
  judgment — sibling overlaps, crowded arrow labels, unknowns with no
  close match — are deliberately left alone: in `--json` every finding
  carries a concrete `fix` plan (or `null`), so an agent decides from data
  instead of prose hints.
  ([#132](https://github.com/MisterGC/grafli/issues/132))
- **Gateable `grafli diagnose` exit codes.** Exit `1` when errors are
  present, `0` otherwise, `--strict` to gate on warnings too (`2` stays
  usage/IO). "Re-run until diagnose passes" no longer needs output
  parsing. ([#131](https://github.com/MisterGC/grafli/issues/131))
- **Persistent scratch board.** Launching `grafli` with no file — a bare
  command, or a Dock/Spotlight click — opens `~/grafli-scratch.grafli`
  instead of a pathless buffer autosave never touched, so a quick sketch
  survives closing the window.
  ([#130](https://github.com/MisterGC/grafli/issues/130))
- **Example-board conformance sweep.** Every board under `examples/` is
  parsed, diagnosed, and render-smoked on each CI run, so a format change
  can't quietly break the exemplars agents learn from.
  ([#133](https://github.com/MisterGC/grafli/issues/133))

### Changed
- The authoring skill's quick reference now inlines the full `%color`
  palette, spells out the `@ box` / `@ note` argument-order asymmetry
  (labels before coordinates for boxes, after for notes; notes take no
  `wxh`), and documents the verify loop: author → `diagnose --fix` →
  `render` → judge what remains.
  ([#127](https://github.com/MisterGC/grafli/issues/127),
  [#128](https://github.com/MisterGC/grafli/issues/128))
- The bundled Markdown editor now requires
  [textli](https://github.com/MisterGC/textli) 0.4
  (`textli-editor>=0.4`), so markdown notes gain TeX math (`$…$` /
  `$$…$$` typeset in the reading view), followable references, and the
  paper surface.
- The `docs` extra floors `pymdown-extensions` at 10.21.3, below which it
  carries PYSEC-2026-2999. Docs tooling only — grafli's runtime
  dependencies are unaffected.

### Fixed
- Unknown `%color` tokens are reported as `unknown-color` warnings with
  the nearest real token ("did you mean `%forest`?") instead of silently
  falling back to the default fill — the miscolor used to be invisible
  until you looked at the render. `*icon` typos gain the same suggestion.
  ([#127](https://github.com/MisterGC/grafli/issues/127))
- Malformed `@ box` / `@ note` lines report what the grammar expected and
  name the likely mistake — a box written coordinates-first is recognized
  as a transposition — instead of demoting to a comment with an
  unhelpful reason.
  ([#128](https://github.com/MisterGC/grafli/issues/128))
- `showcase.grafli` dropped a doc-bodied note whose backing `.md` never
  existed, so it always rendered blank; the new conformance sweep caught
  it.

## [0.6.0] - 2026-07-12

### Added
- **Sketchnote symbol vocabulary.** The visual vocabulary grows from 16
  hardcoded glyphs to a curated 30-symbol taxonomy — 20 *semantic* symbols
  (what a thing is: `person`, `robot`, `gear`, `database`, `target`,
  `lightbulb`, …) and 10 *emphasis* symbols (how much it matters: `star`,
  `heart`, `flame`, `brain`, `repeat`, …) — authored as one hand-editable
  SVG sheet (`grafli/assets/sketchnote_symbols.svg`) and rendered by element
  id, vector-crisp at any zoom.
  ([#120](https://github.com/MisterGC/grafli/issues/120))
- **Badge placement & number badges.** Besides fill (`*star`) and lead
  (`*lead:star`), symbols gain a corner overlay: `*badge:flame` marks a node
  without touching its label layout, and digits are symbols too —
  `*3` / `*badge:7` (1–99) render as circled numbers for sequences and
  rankings. Badges sit on a soft plate so they read on any node colour.
  ([#120](https://github.com/MisterGC/grafli/issues/120),
  [#122](https://github.com/MisterGC/grafli/issues/122))
- **Categorized symbol picker.** Style mode → `i` shows the full set in
  Semantic / Emphasis blocks; `Tab` cycles fill → lead → badge, and typing
  `1`–`9` sets a number badge (a second press appends: `1`,`2` → `12`).
- **Genre playbooks in the authoring skill.** `references/genres.md` gives
  agents one playbook per genre — sketchnote, infographic, software diagrams
  (behavioral / architecture / design) — each with the 10-second job, layout
  archetypes, a closed feature palette, and an expert self-review checklist.
  New expert-reviewed examples: `sketchnote-demo.grafli`,
  `infographic-demo.grafli`; `architecture.grafli` and
  `oauth-callback.grafli` reworked to exemplar quality.
  ([#121](https://github.com/MisterGC/grafli/issues/121))
- **Unknown-symbol diagnostics.** `grafli diagnose` warns when a `*name`
  doesn't exist instead of failing silently at render time.

### Changed
- Legacy glyph names `bulb` and `doc` parse as aliases of `lightbulb` /
  `document` and normalize on the next save; existing boards render
  unchanged. `money` and `link` remain available.
- The bundled Markdown editor now requires
  [textli](https://github.com/MisterGC/textli) 0.3
  (`textli-editor>=0.3`).

### Fixed
- Slide export no longer flags picture-like frames as "overloaded": the
  readable-size floor now applies only to notes that carry substance, so
  short annotations may ride a dense frame without a false warning.
  ([#123](https://github.com/MisterGC/grafli/issues/123))
- `md:` notes keep authored line breaks inside blockquotes on the canvas and
  in PDF/PPTX export — quotes keep their ragged edge.
  ([#124](https://github.com/MisterGC/grafli/issues/124))
- Level-of-detail aggregation headlines (collapsed tiles and cluster hulls)
  render above note markers instead of being hidden behind them; corner
  badges step aside for the attachment glyph and label plates keep clear of
  badges.
- Text stays readable on any fill: the inline editors for box labels and
  connector labels draw on a soft paper backdrop, and LoD aggregation
  captions ("… / N nodes") sit on the same plate.
  ([#126](https://github.com/MisterGC/grafli/issues/126))

## [0.5.0] - 2026-07-10

### Added
- **Connector multi-select.** Shift+click connectors to build a connector
  selection, then format them all at once — the `s c` / `s t` overlay and the
  style-mode direct keys (`h`/`l`, `Shift`+`J`/`K`, `j`/`k`, `a`) apply to
  every selected connector and commit as one undo step; delete removes them
  all. The picks are driven by the last-clicked connector and unify the rest.
  Connector selection stays its own channel (touching a node clears it, and
  vice-versa). ([#115](https://github.com/MisterGC/grafli/issues/115))
- **Connector style mode.** Select a connector and press `s` then `c` for a
  live overlay over its four appearance axes — heads (none / from / to /
  both), line pattern (solid / dashed / dotted), thickness (thin / normal /
  thick), and colour (the box palette) — or `s` then `t` for the label text.
  `j`/`k` move between rows, `h`/`l` cycle a row, `Enter` commits as one undo
  step, `Esc` restores. Connectors gain a `%color` / `#hex` override and a
  `!thin` / `!thick` thickness split out from the old `!thick` style value;
  legacy `!thick` files migrate automatically. The style-mode direct keys
  (`h`/`l` heads, `Shift`+`J`/`K` pattern, `j`/`k` label size, `a` kind) are
  unchanged. ([#114](https://github.com/MisterGC/grafli/issues/114))
- **Per-stop level-of-detail for flows.** A flow can now say how its stops
  render under semantic zoom: `~detail=full|summary|auto` on the flow sets
  the default, a step's `detail=` segment (`bm_all:6:detail=summary`)
  overrides it, and unset keeps today's behavior (follow the global LoD
  toggle). `summary` collapses containers to their headline tiles regardless
  of zoom — ideal for a wide opening stop. Honoured in playback, present
  mode, PDF/PPTX export, and `grafli render`
  (`--detail`, `--step <flow>:<n>`).
  ([#112](https://github.com/MisterGC/grafli/issues/112))
- **Presentation focus fades edge-bleed.** `~focus=complete` (flow-wide or
  per step, `bm_api:focus=complete`) keeps only elements *completely* inside
  the framed viewport at full opacity and blends out the partially visible
  slivers at the frame's edges; a connector stays opaque only when both its
  endpoints are fully shown. `none` (default) shows the frame as-is. Works
  in playback, exports, and `grafli render --focus-mode complete`.
  ([#113](https://github.com/MisterGC/grafli/issues/113))
- **`grafli render --step <flow>:<n>`** renders one flow step exactly as
  playback shows it — the bookmark's framing with the step's resolved
  detail/focus settings — for headless verification of a deck's stops.
  ([#112](https://github.com/MisterGC/grafli/issues/112),
  [#113](https://github.com/MisterGC/grafli/issues/113))
- **The AI skill is now a lean core plus on-demand references.** The bundled
  skill splits into an always-loaded `SKILL.md` (workflow, collaboration
  etiquette, common-mistakes checklist, syntax card) and `references/` files
  the agent opens when needed — full format tables, design principles
  (now covering semantic-zoom authoring, the depth ladder, and a quality bar),
  a much richer presenting guide (`~iso` scoped stops, text slides,
  container-as-slide, auto-flows, PDF/PPTX export incl. corporate templates),
  and a new **thinking-boards** reference (decision boards, tension maps,
  question landscapes, deliberate incompleteness). `grafli skill install`
  copies the whole directory, `check` compares versions, and bare
  `grafli skill` prints the full single-file build (`--core` for just the
  core). ([#108](https://github.com/MisterGC/grafli/issues/108))
- **`grafli diagnose` reports dropped lines as errors.** A malformed directive
  or misplaced modifier used to silently remove the element from the render;
  it now surfaces as a `parse-error` finding with the line number — the
  scariest AI/hand-edit failure class is machine-checkable.
  ([#109](https://github.com/MisterGC/grafli/issues/109))
- **Agent-support CLI.** `grafli inspect --json` reports resolved geometry
  (element bounds, container inner rects, sibling gaps, next free slot);
  `grafli render` gains `--focus <ids>`, `--bookmark <id>` and `--lod`
  (the zoomed-out semantic-zoom reading) for targeted verification; and
  `grafli export --check [--json]` dry-runs a deck and reports overloaded
  slides, dangling bookmark/step refs, and missing vault docs without
  writing the file. ([#110](https://github.com/MisterGC/grafli/issues/110))
- **Quotes inside labels.** Single-line quoted text (box/arrow/bookmark/flow
  labels, descriptions, note text, the footer) now supports the `\"` escape,
  and the serializer emits it — `@ box a "Say \"hi\"" …` round-trips.
  ([#110](https://github.com/MisterGC/grafli/issues/110))

- **The Markdown editor owns its help (<kbd>F1</kbd>).** The zen / `textli` editor
  now shows its own, up-to-date help — covering the reading view, comments, and
  suggestions — with <kbd>F1</kbd>, whether it's hosted in grafli or (soon) run
  standalone. grafli's canvas <kbd>F1</kbd> now covers only the diagram.
- **Suggestions (track changes) in the reading view.** Beyond comments, the zen /
  `textli` reading view now speaks the full [CriticMarkup](http://criticmarkup.com/)
  vocabulary — `{++insert++}`, `{--delete--}`, `{~~old~>new~~}` — rendered as
  track changes: removals wear a strong strike line, additions are in a subtle
  zen red. Step through with <kbd>]</kbd><kbd>s</kbd> / <kbd>[</kbd><kbd>s</kbd>
  and **accept** (<kbd>a</kbd>) / **reject** (<kbd>x</kbd>) each — advancing to the
  next decision — or all at once (<kbd>Shift</kbd>+<kbd>A</kbd> /
  <kbd>Shift</kbd>+<kbd>X</kbd>), with an animated swap and single-undo source
  edits. **Author** a change by selecting a
  span and pressing <kbd>s</kbd> (replace / delete / insert). <kbd>g</kbd><kbd>c</kbd>
  opens a changes overview jump-list; <kbd>p</kbd> toggles a clean preview of the
  accepted prose. Marks live inline in the Markdown, so AI-proposed edits
  round-trip through the file and git and are reviewed key-by-key instead of
  diff-hunted.
- **Adjustable editor width.** The textli / zen markdown editor's content column
  can now be widened or narrowed from the keyboard — <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>→</kbd>
  wider, <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>←</kbd> narrower,
  <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>↓</kbd> reset — alongside the existing
  font-size zoom (<kbd>Ctrl</kbd>+<kbd>+</kbd>/<kbd>-</kbd>/<kbd>0</kbd>). The
  preference persists across sessions.

### Changed
- **The Markdown editor is now [textli](https://github.com/MisterGC/textli), its
  own package.** The editor that grew inside grafli (zen writing surface, reading
  view, comments, suggestions) moved to a separate repository and is consumed as
  the [`textli-editor`](https://pypi.org/project/textli-editor/) dependency —
  same editor, same keys, now also installable standalone. The bundled copy and
  grafli's own `textli` console script are gone; the `textli` command now comes
  with the package. grafli now requires `textli-editor` 0.2 or newer.

### Fixed
- **Playback captions no longer cut off.** The flow overlay used to elide
  the stop's title and description to one line each; it now shows the full
  text, word-wrapped, and surfaces the stop's active detail/focus settings
  in its hint line. Descriptions get a 280-character authoring budget:
  enforced in the Flows-tab inline editor, flagged by `grafli export
  --check` (`[overlong-caption]`) for existing files — never truncated.
  ([#111](https://github.com/MisterGC/grafli/issues/111))

## [0.4.0] - 2026-06-28

### Added
- **`textli` — standalone markdown editor.** Launch grafli's focused Zen
  editor on any file without the diagram app: `textli notes.md`. It's the same
  editor grafli uses for notes — vim-navigable, with the rendered reading view
  (⌘R) — now usable on its own. Autosaves while you edit (and creates the file
  on first save if it doesn't exist yet), so important states are captured via
  git/SCM rather than a manual save action. Open at a specific spot and in a
  chosen mode: `textli notes.md#design-decisions` scrolls to that heading, and
  `-r`/`--read` opens straight into the rendered reading view (default is the
  editable write view). The `path#heading-slug` form is a plain markdown
  fragment, so a grafli node can link to a precise location in a doc.
- **Inline comments in the reading view.** The zen editor's rendered view
  (<kbd>⌘R</kbd>) is now caret-based and vim-navigable, and you can comment on a
  span of text: select it in **visual mode** (<kbd>v</kbd> + motions), press
  <kbd>c</kbd>, and type the comment. Comments are stored inline in the Markdown
  as [CriticMarkup](http://criticmarkup.com/) (`{==span==}{>>comment<<}`) — they
  travel with the file and diff in git, no sidecar. The reading view keeps the
  prose the focus: the comment body is hidden and the span wears a subtle
  highlight; a comment surfaces only when you ask for it. Step between comments
  with <kbd>]c</kbd>/<kbd>[c</kbd>, <kbd>Enter</kbd> reveals & edits one inline
  (while editing, <kbd>Enter</kbd> saves, <kbd>⇧Enter</kbd> is a line break,
  <kbd>Esc</kbd> cancels), <kbd>⇧D</kbd> deletes it. You never type the markup by
  hand.
- **READ / WRITE mode flash.** Toggling the zen editor's rendered view
  (<kbd>⌘R</kbd>) briefly flashes a big, blocky **READ** or **WRITE** in the
  centre and fades it out — anchoring the change without needing a permanent
  mode indicator (the state is also legible from the styling).
- **Level-of-Detail / semantic zoom.** Zooming far out now simplifies the
  canvas instead of shrinking everything into unreadable mush:
  - **Containers collapse by their own size, smallest first** — like a map where
    a small town's label vanishes before a city's. Each container folds when
    *its own* children get too small to read on screen, so a small group doesn't
    wait on a large same-level sibling; a **cascade guarantee** still folds the
    innermost containers first and never folds a parent before a tile it would
    subsume. Folding triggers **a shade early** — while a fresh tile is still
    large enough to read at a comfortable size rather than only once its interior
    is already a thumbnail — and a container is **always fully detailed at 100%
    zoom** (aggregation is a zoom-*out* affordance). The zoom-out floor also
    **drops far enough to reach the coarsest top-level tile**, so the whole-board
    overview is always attainable. A collapsed container becomes a single tile —
    its counter-scaled headline (kept legible like a place name on a map, sized
    from the tile's **area** so a wide-flat tile still reads boldly, **wrapping
    across lines** and shrinking its font only if it would still overflow the
    tile) plus a child-count badge — and its children hide. Boundary-crossing
    arrows re-route to the tile; internal edges vanish.
  - **Every simplified node speaks one "there's content here" language.** A leaf
    whose label is too small keeps its colour and shows **skeleton bars** where
    the label was; a connector **label** hides once it drops below the same
    legibility floor (and its line redraws unbroken — no leftover gap).
  - **Notes are first-class nodes.** A notes-only container (a legend) collapses
    to a tile like any container; a standalone note that gets too small shows a
    **text marker** — its plate with skeleton bars and a semantic accent tick
    (task / question / info) — instead of vanishing; a note inside a collapsed
    container is subsumed into its tile. Images inside a collapsed container are
    subsumed too; a standalone image stays (a shrunk image is still a legible
    thumbnail).
  - A **parent-less cluster** (a connected, spatially-compact group of ≥3 loose
    nodes) collapses behind a concave **"bubble" hull** — a tight organic
    outline (Qt path unions, padding adapted to node size) labelled by its hub
    node and count, with outside arrows re-attaching to the outline. The hull
    peels on its **own legibility** (once every member's label is too small to
    read), the leaf-level twin of a container folding when its children shrink —
    including a cluster sitting **among already-collapsed peers** (boxes subsumed
    by a neighbouring tile no longer block it).
  - A hysteresis band keeps threshold crossings from flickering while you scrub
    the zoom.
  - Aggregated nodes (tiles and hulls) are **read-only** — you edit at full
    detail, reached by zooming in, toggling LoD off, or **double-clicking the
    tile/hull to fly into it**. (This also closes a desync where dragging a
    collapsed container would have left its children behind.)
  - LoD-generated proxies are **visually distinct from real elements**: tiles
    and hulls both carry an aggregation cue (stacked "notebook" edges / an
    offset shadow behind a solid outline). When an aggregate's members don't
    share a colour it renders **neutral grey** rather than borrowing one
    member's.
  - The **LoD state is surfaced**: a status-bar indicator (`◧ LoD` while
    summarizing, `LoD off` when toggled off), and the **minimap outlines the
    currently-collapsed regions** against its always-full-detail view.
  - **Aggregation tracks live edits.** Adding, deleting, connecting, moving or
    reparenting elements — and undo/redo — update the zoomed-out view
    immediately (a newly added cluster grows its hull without reopening the
    file), instead of reflecting only what was on the board at open time. The
    rebuild is debounced to gesture boundaries, so the canvas stays responsive.
    See issue #106.
  Toggle the whole thing with `⇧D` (on by default; off restores the
  uniform-shrink behaviour) — see issue #103. Ships with an
  `examples/lod-demo.grafli` board built to show it off.
- **Bookmarks & flows — guided tours of a graph.** Capture **bookmarks**
  (named viewpoints) and string them into **flows** — ordered, narrated tours
  that play in-app, present fullscreen, or export to slides. Both live in the
  `.grafli` file as plain-text v2 directives (`@ bookmark` / `@ flow`), so they
  diff in git and an agent can author them.
  - **Semantic bookmarks.** A bookmark frames a set of element *ids*, not raw
    coordinates, so it stays correct when the layout changes; an optional
    isolate mode renders only the framed items. Capture the current view with
    `gb` (logical / by selection) or `gB` (exact viewport); `gf` records a flow.
  - **Playback & present.** Step a flow manually or auto-play with per-step
    dwell times; `p` cycles paused → playing → looping; `F5` presents
    fullscreen with on-canvas captions. A dedicated **Flows** side-panel tab
    shows slide-card previews with inline editing, and a flow can be
    **auto-generated** from a node's neighbourhood.
  - **Export to PDF & PowerPoint.** Export a flow as a slide deck — a title
    slide plus one slide per stop, the step description as caption. Single-note
    steps export as **native, clickable text slides**; scoped steps render only
    their framed items. In-app buttons, or headless
    `grafli export <file> tour.pdf --flow <id>`. (PowerPoint export, including
    onto an existing template, is detailed below.)
- **Parse problems are surfaced, not swallowed.** When a line can't be
  interpreted (a malformed `@` directive, an unterminated `"""` note block) the
  parser still keeps it as a comment — but now *records* it and the app shows a
  warning toast on open/reload (`⚠ N lines couldn't be parsed (line …) — kept
  as comments`), and `grafli diagnose` reports each as an `error`. Previously a
  small AI/hand-edit syntax slip silently dropped the element from the diagram
  with no indication anything was wrong. A file that isn't a grafli board at all
  (e.g. a Markdown doc opened by mistake — no header, most lines unparseable) is
  recognised as such and reported plainly ("doesn't look like a grafli file")
  rather than as a board with N broken lines.
- **Running-build indicator in the status bar.** A small `branch@sha` (with `*`
  when the tree is dirty) for dev/editable checkouts — so it's obvious at a
  glance whether a relaunch actually picked up new code (a packaged install
  shows `vX.Y.Z` instead).
- **Over-long notes are capped on the canvas.** A note taller than ~12 lines
  is clipped to a readable height with a soft bottom fade and a clear
  `⌄ N more lines · double-click to open` pill — so a stray long note can't
  dominate the board, and it's obvious the full text lives in the editor
  (the note's clickable footprint is the displayed, capped area).
- **Zen Markdown editor: rendered reading view, simpler modes.** The editor
  now **opens ready to type** (no more read-only-on-open), and reading is a
  proper **rendered view** rather than read-only source: `⌘R` toggles between
  the source editor and a formatted Markdown render (headings, bold, lists,
  links), navigable with **vim keys** (`j`/`k`, `Ctrl+d`/`u`, `Ctrl+f`/`b`,
  `gg`/`G`). `⌘↵` expands the card to fill the window; `⌘.` toggles the
  section-focus dim (everything but the current paragraph — now **off by
  default**). The old `⌘W` read-only/write toggle is gone (redundant);
  `⌘P` print and `⌘±` font zoom stay. Doc-backed notes autosave (with a
  flush on close) and the source view’s help reflects the new keys.
- **Trackpad-native pan & zoom.** Two-finger trackpad scroll now **pans** the
  canvas (it used to zoom), pinch-to-zoom works via native gestures, and
  `Ctrl`/`⌘`+scroll zooms — matching how a modern canvas app behaves. The
  trackpad-vs-mouse distinction uses the gesture source, so **mouse wheels
  always zoom — including high-resolution / Bluetooth wheels** that emit
  pixel-precise deltas — now **proportional** to the scroll amount (partial
  and fast scrolls zoom smoothly instead of in fixed steps).
- **Zoom limits with rubber-band feedback.** Zoom is now bounded so you can't
  get lost: zoom-in caps at 500%, and zoom-out is content-aware (stops once the
  board fills ~30% of the viewport, so a small board never shrinks to a speck
  dwarfed by the minimap). Hitting a limit gives a tactile bounce plus a brief
  message ("Max zoom" / "Min zoom — ⇧Z to fit"). Applies to wheel, `+`/`-`,
  and the zoom animations alike.
- **Hero text size `~4xl` (+ short aliases).** A new top size tier (`~4xl`,
  60 pt) for full-page sketchnote titles, reachable as a `4XL` row in the text
  grid. The multi-x tiers now also accept the short modern aliases `~2xl` /
  `~3xl` / `~4xl` (for `~xxlarge` / `~xxxlarge` / `~xxxxlarge`); files keep
  whichever form you write.
- **Notes can drop their background plate (`!flat`).** A note can now render
  with no beige plate, so a hand-lettered title or header sits directly on the
  canvas — beige plate (default) or nothing, two states only. Choose it from
  the colour picker (style mode → `c`) on a note. Pairs naturally with the
  display-lettering flags below.
- **Display lettering for notes (`!outline` / `!shadow`).** Two new text-style
  flags turn a note into a hand-lettered sketchnote header: `!outline` draws
  hollow letters, `!shadow` adds drop-shadow depth, and they layer on `~size`
  and `!bold` — `~xxlarge !outline` for a big hollow title, `~xxlarge !bold
  !shadow` for a 3D one. Set them from the text grid (style mode → `t`): `o`
  toggles outline, `s` toggles shadow (notes only, alongside `Tab` for the
  font). No new render mode — just more text styling, true to grafli's
  plain-text nature.
- **Selected element highlighted on the minimap.** The currently selected
  box, note, or image now shows as an amber glow ring on the RTS-style
  minimap — a radar "blip" that locates your selection at a glance, even when
  it's scrolled off-screen.
- **Clickable task lists in markdown notes.** GitHub-style task checkboxes
  in a markdown note (`- [ ]` / `- [x]`) are now interactive: click anywhere
  on the line to tick or untick it — no editing markdown by hand. The toggle
  rewrites just that one checkbox in the note's source (a one-character diff),
  saves, and is a single undo step. A `[text](url)` link on the same line
  still opens on click; the rest of the line toggles.
- **Handwritten notes.** Notes now render in the bundled Patrick Hand face by
  default — a warmer, sketchnote feel — while box labels stay monospace
  (structure). `!mono` (and `code:` notes) keep the monospace face for code.
  Toggle a note's font with `Tab` in the text grid. (Restores the long-dormant
  `NOTE_FONT_FAMILY` / `"" vs mono` intent.) The style-mode text grid moved
  from `s` to `t` (`s` → `t` = "style → text").
- **Text emphasis + a type grid.** Box labels and notes can now be **bold**
  and/or *italic* (`!bold` / `!italic`, layered on `~size`) — the missing
  emphasis dimension for visual-note hierarchy. Set it visually from a text
  grid: **style mode → `t`** opens a size (rows) × style (Regular / Bold /
  Italic / Bold+Italic, columns) matrix with live preview — `hjkl` to move,
  `Enter` to confirm, `Esc` to cancel. Works on boxes and notes. Bold renders
  crisply on both faces: the monospace UI font bundles a real Bold weight,
  and the handwritten Patrick Hand face (which ships none) gets a
  painter-level faux-bold so its bold no longer reads as regular.
- **Visual vocabulary — glyph boxes & notes.** A box or note can carry a
  curated line icon via the `*name` sigil (e.g. `*bulb`, `*warning`,
  `*database`), with two placements: *fill* (`*bulb`) makes the glyph the
  body with the label as a caption — a framed concept node on a box, a
  borderless marker on a note; *lead* (`*lead:lock`) puts a small glyph left
  of the label, which stays primary — labeled items and flags on existing
  nodes. 16 monochrome icons (person, gear, cloud, database, warning, bulb,
  check, cross, money, clock, doc, lock, flag, star, link, question). Pick
  from a live-preview grid: **style mode → `i`** (`hjkl` to move, `Tab` to
  toggle fill ↔ lead, `Enter` to confirm, `Esc` to cancel), with a "none"
  cell to clear. Works on boxes and notes alike.
- **Visual colour picker with live preview.** In style mode, <kbd>c</kbd>
  opens a colour grid beside the selection: navigate the palette with
  <kbd>h</kbd><kbd>j</kbd><kbd>k</kbd><kbd>l</kbd> and the box(es) recolour
  live as you move, <kbd>Enter</kbd> commits (one undo step), <kbd>Esc</kbd>
  reverts. Replaces the blind <kbd>h</kbd>/<kbd>l</kbd> colour cycling;
  <kbd>j</kbd>/<kbd>k</kbd> still size text.
- **Five more node colours.** The palette gains `%clay`, `%teal`,
  `%rose`, `%forest` and `%plum` — muted red / teal / pink / deep-green /
  deep-purple tuned to the existing desaturated tokens — filling the gaps
  in the colour grid.
- **Smart alignment guides while dragging.** Free-moving a single box,
  note or image now snaps its edges and centres to nearby elements,
  drawing thin guide lines where they line up — Figma/Keynote-style —
  and works whether or not grid-snap is on (grid is the fallback on any
  axis alignment didn't already pin). Mode badges pop in with a subtle
  overshoot and deleted elements pop out where they were, so the canvas
  feels more tactile without adding any chrome. Multi-element drags keep
  their relative layout (alignment applies to single-selection drags).
- **RTS-style minimap.** The minimap reads like a tactical radar: the
  viewport indicator is now a camera box with corner brackets, the radar
  is framed by subtle HUD corner brackets and laid over a faint grid —
  drawn in the minimap's own muted-blue accent so it fits the rest of the
  palette. All static (no animation).
- **Typed vault attachments; markdown notes become doc-bodied** ([#95]).
  The single `&url` attachment grows explicit kinds: `&link:<url>`
  (opens externally — the only kind that may point outside the board),
  `&doc:<name>` (a markdown document in the board's `<stem>-res/`
  vault) and `&graph:<name>` (a sub-board in the vault). A doc attached
  to a *note* renders as its body — that is what a markdown note now
  is: `@ note arch 600,0 &doc` plus a pristine `arch.md`, so prose
  diffs line-by-line in git and agents can read/rewrite a note without
  touching the board. Inline `md:` notes keep parsing forever and
  auto-convert on first save (announced via toast); legacy `&url`
  values classify on load and normalize on save. Multiline inline
  notes now default to the `"""` block form. Doc lifecycle: deleting
  an element keeps its doc (with a hint), Shift+Delete removes the doc
  too (refusing while shared; undo restores body and file), and the
  new `grafli vault <file>` CLI lists referenced / missing /
  unreferenced docs with `--clean` / `--delete <name>` for explicit
  removal. External edits to vault docs live-reload via one
  consolidated watcher; `grafli diagnose` reports missing and
  unreferenced docs.
- **PowerPoint export onto an existing template.** The flow → `.pptx`
  export can now drop onto an existing `.pptx`, keeping its master,
  theme, fonts and slide size: the slide title fills the template's
  title placeholder, the diagram fits the body placeholder's region
  (respecting the template's header / footer / logo), and grafli's own
  chrome, footer and progress counter are dropped — the template
  supplies its own. The corporate look applies with no manual
  restyling. Existing slides in the template are stripped first, and the
  template's own page size is adopted (4:3 templates letterbox the
  diagram). In the app the **Flow PPTX** export offers it under *Use a
  template…* (with layout pickers); headless via `--template`,
  `--title-layout` and `--content-layout`. The exporter geometry is now
  page-size agnostic, shared by the from-scratch and template paths.
- **Inline vim-capable note editing** ([#66]). Editing a note (`e` /
  double-click) now opens a small vim editor in place on the canvas —
  the same keybindings as the full-window zen editor, without leaving
  the diagram. Opens in INSERT (type right away); `Esc` drops to NORMAL,
  a second `Esc` commits, `Shift+Esc` discards, clicking away commits.
  Markdown (`md:`) notes are syntax-highlighted while editing. The
  editor lives in a new dependency-clean `grafli.editor` package so the
  reusable widget can later move into a standalone editor project.
- **`E` opens the zen editor on a note's own text** ([#66]). For longer
  prose, `Shift+E` on a note now opens the full-window zen editor seeded
  with the note's text and writes the result straight back — instead of
  implicitly creating an attached markdown file. Boxes and images keep
  the attached-markdown behaviour.
- **Markdown-mode notes** ([#65]). A note whose first non-empty line is
  `md:` (or `markdown:`) renders its body as a small subset of
  GitHub-flavoured Markdown — headings, bullet / ordered / task lists,
  blockquotes, horizontal rules, fenced and inline code (on a muted
  plate), inline `**bold**` / `*italic*` / `~~strike~~`, and clickable
  `[text](url)` links. A sibling of code-mode: a formatted block on the
  same beige plate with near-black body text. Rendered via Qt's
  `QTextDocument` Markdown engine, so it honours `~size` / `~width` and
  drag-to-resize like other notes.
- **Resize a node by dragging its corners.** A selected box shows resize
  handles; dragging a corner scales the node — its size *and* its label — with
  <kbd>Shift</kbd> to lock the aspect ratio. Connector widths scale with node
  size too. (Replaces the earlier `!ratio` / `!fit` flag experiment.)
- **Drag a node onto another to nest it.** Dropping a box (or image) over
  another makes it a child at the cursor: the parent auto-grows to fit the drop
  with a live dashed preview, reserves its headline band, keeps children inside,
  and shrinks back when its last child leaves — so containment is a direct drag,
  not a syntax edit ([#73], [#74], [#75], [#76]).
- **Notes and images can be first-class graph nodes.** Connect a note or image
  with a real arrow and it joins the graph — traversable by `Alt`
  graph-navigation and auto-flows — rather than staying a decorative
  annotation. Connectors carry an explicit kind: in arrow style mode, `s` then
  `a` toggles annotation ↔ graph edge (sticky, so new connectors inherit the
  choice), and a graph-edge note no longer triggers the annotation-dimming
  spotlight ([#85]).
- **Fine-grained numeric text sizes.** Box and note `~size` accepts numeric
  point values, not just the named tiers, and container / parent boxes can take
  any size too (previously pinned small) ([#82]).
- **Image resize handles.** A selected image shows corner handles, making
  aspect-locked corner-drag resize discoverable ([#78]).
- **`gz` — focus, then fly back.** `gz` zooms to fit the current selection;
  press it again to return to the previous overview — a one-key
  overview → focus → overview loop.
- **Zoom anchors on the selection.** `+` / `-` now zoom centred on the current
  selection (falling back to the viewport centre when nothing is selected), so
  zooming keeps the thing you care about in view ([#69]).
- **Right-mouse-button pan.** Drag with the right mouse button to pan the
  canvas; the canvas context menu is suppressed so the drag isn't interrupted.
- **Snap grid with three modes.** The grid cycles off → visual → snap
  (remembered across restarts); snap points draw as small crosses ([#77]).
- **Resizable side panel.** The panel / canvas splitter is draggable (with a
  content-floor minimum) and its width persists across runs.
- **Window pins to the primary screen.** grafli opens on the primary display so
  a sleeping or disconnected external monitor can't swallow the window.
- **Clipboard paste prefers the fresher image.** Pasting compares grafli's
  internal copy buffer against the system clipboard and uses whichever is more
  recent, so an external screenshot isn't shadowed by a stale internal copy
  ([#81]).
- **Coordinates quantize to integers on save.** Element positions and sizes are
  written as whole pixels, so a moved box is a one-line diff instead of a wall
  of sub-pixel float noise — keeping `.grafli` files clean in git ([#20]).

### Fixed
- **Reading view scrolls back to the top after jumping to the end.** Pressing
  `G` to jump to the bottom of a long document in the rendered reading view, then
  scrolling up, could stop short of the beginning (only `gg` recovered it) — the
  Markdown layout was still being computed lazily, so the scroll range was an
  estimate. Entering the reading view now settles the layout up front, so jumps
  and scrolling work against the real document height immediately.
- **Opening a file reliably frames it and focuses the canvas.** A board could
  open off-screen (the on-open zoom-to-fit fired before the window had its real
  size, leaving the view at 1:1 near the origin) and the canvas didn't grab
  keyboard focus, so `M` / `⇧Z` did nothing until you clicked it — together
  reading as a frozen app on a blank canvas. The fit now defers past an unsized
  viewport and re-fits as the window reaches its real size, and the canvas takes
  focus the moment a buffer loads.
- **Reliable zoom-to-fit on load.** Opening a board now frames it correctly:
  the canvas scrollbars are hidden (a scrollbar toggling mid-`fitInView` used
  to shrink the viewport and throw the fit off), re-opening or
  single-instance-forwarding a file re-fits it instead of restoring a stale
  view, and images-only boards now fit too.
- **Lead-glyph box labels no longer overflow.** A box with a `*lead:` icon
  offset its label by the icon gutter but still wrapped at the full width, so
  long labels ran past the right edge. The wrap width now reserves the gutter.
- **Crisp flow / step previews on hi-dpi displays.** The Flows panel
  thumbnails were painted at logical resolution and upscaled by the
  display, reading blurry on Retina screens. They now render and scale
  in device pixels, get a hairline slide frame so each preview reads as
  a slide against the paper card, and step numbers no longer clip at
  two digits.
- **Sharper exported diagrams.** The PPTX diagram raster goes from 2x
  to 4x slide points (~288 DPI, on par with the PDF's 300), and all
  diagram rasters (PPTX, PDF, panel thumbnails, cover collage) now use
  smooth pixmap resampling like the canvas does — embedded screenshots
  no longer alias when scaled.
- **Text slides now size like playback frames them.** A text-slide note
  used to be typeset at a fixed point band (capped at 30 pt), so short
  notes floated small mid-slide instead of filling it like the zoomed
  note does in the app. Both the PDF and PPTX exporters (and the Flows
  panel thumbnails) now mirror playback's `fitInView` zoom: the note
  block is fitted into the slide's hero area and its font scaled by the
  same factor, capped at 60 pt; notes too dense for that keep the old
  shrink-to-fit band so nothing goes sub-readable. The parity fit lives
  in the shared slide-plan layer so both formats stay in lock-step.
- **Minimap notes are distinct and sized to the real note.** Notes now
  render scaled to their rendered dimensions (like boxes) instead of a
  fixed blue square, and draw as a light "card" with an accent-colored
  border and a few text lines — so they read as text at a glance, stay
  high-contrast against the panel, and keep their task / question /
  discussion colour.

## [0.3.0] - 2026-05-09

### Added
- **Notes auto-wrap to a width budget** ([#27]). Plain-text and code-mode
  notes now soft-wrap to **80 characters by default** — long
  AI-generated sentences flow onto multiple readable lines instead of
  running off the canvas. Explicit `\n`, blank lines, and leading
  indentation are preserved across wraps. Code-mode continuations use
  a two-space hanging indent so block structure stays visible.
- **Per-note width override** via `~width=N` modifier ([#28]) (placed after
  `~size`, before `!style`), e.g.
  `@ note n1 0,0 "..." ~small ~width=60`.
- **Drag-to-resize note width** ([#29]). The right edge of plain-text and
  code-mode notes is now a horizontal resize handle: hover shows
  `SizeHorCursor`, drag updates `wrap_chars` live and persists as
  `~width=N` on next save. Height auto-derives from the wrapped
  content.
- **Search (`/`) is now a dim-filter** ([#30]). Typing dims everything that
  doesn't match to 8% opacity so hits stand out across the canvas.
  `Tab` / `Shift+Tab` cycle between matches with an animated zoom and
  the selection follows; `Enter` dismisses the input but keeps the
  filter so you can pan/zoom around the highlighted set; `Esc`
  clears the filter. Matches search box label + id and note text
  (case-insensitive substring). The filter is mutually exclusive
  with focus / complexity / arrow-dim — opening one closes the
  others. The minimap now reflects the dimmed set so off-screen
  hits are still visible at a glance. The search input is a
  viewport overlay (drawn in viewport coordinates) so it stays put
  while you pan and zoom — earlier it was a scene item that scaled
  and scrolled away with the canvas. `/` also works on non-US
  layouts where typing the slash needs Shift+7.

### Changed
- **Zoom hotkeys redesigned** ([#31]). `z` now zooms *in* to the next step
  in `25% → 50% → 100% → 150%`, wrapping back to 25% after 150%.
  Works regardless of selection state. Direction is always "in",
  so a single keypress is predictable; if you ever need to go
  smaller you keep pressing until it wraps. `Shift+Z` zooms to fit
  the whole graph.
- **Search cycling pins zoom at 100%** ([#32]). Tabbing through search
  matches now lands at a consistent 100% zoom each time, so hits
  are easy to compare regardless of where the user was zoomed
  before. Previously the view fit each match individually,
  producing wildly different zoom levels per result.

### Fixed
- **Autoscroll fights leftward drags on oversize parents** ([#33]). The
  drag-autoscroll timer triggered whenever any edge of the dragged
  item was past a viewport-edge margin — for a parent box wider or
  taller than the viewport that was always true, so dragging left
  scrolled right. Autoscroll is now driven by the **cursor's**
  distance from the viewport edges, which is what reflects user
  intent. If the cursor leaves the viewport entirely mid-drag, the
  timer pauses rather than guessing direction.
- **`grafli render` clipped wide-and-short diagrams** ([#34]). Setting
  `QImage.setDevicePixelRatio(2)` *before* `QGraphicsScene.render(...)`
  with a null target rect made Qt drop most of the scene — the bug
  surfaced only for certain aspect ratios (LR pipelines like the new
  skill-pipeline diagram on `docs/ai.md` rendered to a near-blank PNG).
  The render path now passes an explicit pixel-extent target rect and
  defers the DPR setting until after the paint completes. Tall diagrams
  (e.g. the RPG-engine example) were also subtly affected; the fix
  produces complete renders for both shapes.

[#20]: https://github.com/MisterGC/grafli/issues/20
[#27]: https://github.com/MisterGC/grafli/issues/27
[#28]: https://github.com/MisterGC/grafli/issues/28
[#29]: https://github.com/MisterGC/grafli/issues/29
[#30]: https://github.com/MisterGC/grafli/issues/30
[#31]: https://github.com/MisterGC/grafli/issues/31
[#32]: https://github.com/MisterGC/grafli/issues/32
[#33]: https://github.com/MisterGC/grafli/issues/33
[#34]: https://github.com/MisterGC/grafli/issues/34
[#65]: https://github.com/MisterGC/grafli/issues/65
[#66]: https://github.com/MisterGC/grafli/issues/66
[#69]: https://github.com/MisterGC/grafli/issues/69
[#73]: https://github.com/MisterGC/grafli/issues/73
[#74]: https://github.com/MisterGC/grafli/issues/74
[#75]: https://github.com/MisterGC/grafli/issues/75
[#76]: https://github.com/MisterGC/grafli/issues/76
[#77]: https://github.com/MisterGC/grafli/issues/77
[#78]: https://github.com/MisterGC/grafli/issues/78
[#81]: https://github.com/MisterGC/grafli/issues/81
[#82]: https://github.com/MisterGC/grafli/issues/82
[#85]: https://github.com/MisterGC/grafli/issues/85
[#95]: https://github.com/MisterGC/grafli/issues/95

## [0.2.0] - 2026-05-05

### Added
- **AI skill bundled with the package.** `grafli/skills/grafli/SKILL.md`
  ships inside the wheel; extract via `grafli skill` (prints to stdout)
  or `grafli skill -o SKILL.md`. The skill teaches Claude Code,
  OpenCode, or Codex CLI agents how to author idiomatic `.grafli`
  files — format reference, planning loop, layout discipline,
  code-mode style guidance, common-mistakes checklist. Triggers only
  on explicit visualization requests so it doesn't pollute unrelated
  conversations.
- **`grafli render` CLI** — headless PNG / SVG render of a `.grafli`
  file without opening a window:
  `grafli render input.grafli output.png [--width N] [--padding N]`.
  Useful for docs-as-code workflows, snapshot tests, and skill
  iteration. Uses `QT_QPA_PLATFORM=offscreen` automatically.
- **"Pair with your AI" docs section** — README adds an install /
  usage block right after the screenshot. New `docs/ai.md` page
  covers the longer story (why a skill, what it triggers on, render
  workflow, graph + code-mode pattern). Fourth pillar added to the
  homepage *Why grafli* row.

### Fixed
- `examples/architecture.grafli` referenced an attached PNG that was
  never committed — the example now ships with its companion image
  so the diagram renders cleanly out of the box.

## [0.1.1] - 2026-05-03

### Fixed
- `RuntimeError: libshiboken: Internal C++ object … already deleted`
  when switching modes (via the side-panel buttons or `n` / `t` / `c`
  shortcuts) after a file open or scene reload. The floating mode
  badge's Python references survived the scene rebuild that auto-deletes
  their C++ counterparts; the next mode switch tried to remove the dead
  items. The badge cleanup is now defensive and the references are
  reset on `load_board`.

## [0.1.0] - 2026-05-03

First public release of grafli on PyPI.

### Added

#### Editing
- Modal editing — Select (`v`), Rect (`n`), Text (`t`), Connect (`c`).
  Click without modifier creates one element and exits to Select; hold
  `Shift` while clicking to stay in the create mode for rapid placement.
- **Ghost preview in create modes** — a semi-transparent box / note
  follows the cursor with prefilled placeholder text (*A Node* /
  *Some text …*). The placeholder also lands on the created element so
  the auto-opened editor is ready for type-replace.
- Style sub-mode (`s`) and dimension sub-mode (`d`) for color, size, and
  resize without leaving the keyboard.
- Directional creation — `Ctrl+h` / `Ctrl+k` / `Ctrl+l` spawn a connected
  neighbor box (with arrow); `o` / `O` create adjacent boxes below /
  above the selection.
- Smart arrow routing — edges snap to the nearest box boundary;
  bidirectional pairs merge automatically.
- Undo/redo with up to 50 history states; copy/paste with `y` / `p`.

#### Diagram primitives
- **Boxes** with labels, anchored placement, free nesting via `>parent`,
  and color/size sub-mode cycling.
- **Arrows** with directional, bidirectional, and headless operators
  (`->`, `<-`, `<->`, `--`), optional labels, and dashed/flat styles.
- **Notes** — free-form text blocks, optionally child of any box.
- **Color tokens** — `%primary`, `%secondary`, `%tertiary`, `%accent`,
  `%subtle`, `%muted`, plus arbitrary `#rrggbb` hex.

#### Annotations
- **Tasks** (`T:`) and **questions** (`Q:`) lead-prefixes render with
  distinct colors so review work is visible at a glance. Both prefixes
  are case-insensitive and accept long forms (`TODO:` / `todo:`,
  `QUESTION:` / `question:`); the rendered badge is normalised to the
  short form for visual consistency.
- **Threaded discussions** — multi-speaker notes (`AI:`, `Reviewer:`,
  arbitrary speaker names) format as conversation bubbles inside a
  single note.
- **Code-mode notes** — lines starting with `code:` render as a
  stylized pseudocode block for review-oriented diagrams:
    - The first body line is the **function signature**, rendered bold
      with a divider rule beneath. Indentation carries block structure;
      indent guides are drawn automatically. Trailing `:` on keywords
      is optional.
    - **Flow keywords** (blue, bold): `if`, `else`, `for`, `while`,
      `try`, `catch`, `return`, `call`, `await`, `emit`, `state`.
    - **Contract keywords** (red, bold): `pre`, `post`, `assert`,
      `verify`, `risk`, `err`. Reviewer's eye lands here first.
    - **Clickable `@path:line` refs** open the file at that line in the
      configured editor (`editor/command` setting; auto-detects `code` /
      `cursor` / `subl`; falls back to `QDesktopServices`).
    - **Italic, muted comments** with `# …`. Plain assignments
      (`out = []`) need no keyword. String / hex / number / boolean
      literals are tokenised as values.
- **Semantic edge-label prefixes** — `call:`, `data:`, `event:`,
  `state:`, `step:`, `verify:`, `owns:`, `depends:`, `risk:`, `note:`
  render as colored chips on arrows and tint the edge.
- **Markdown resources** — attach a markdown file to any element and
  edit it in a full-window zen editor with vim-style keybindings.
- **URLs** on any element — `W` to set, `Return` to open in browser.

#### Navigation
- Fuzzy **search** by label with `/`.
- **Jump labels** (`Ctrl+J`) overlay one- or two-character labels on
  every visible item; press the label to select.
- **Graph navigation** — hold `Alt` to see connector keys; chain hops
  along edges chord by chord.
- **Hierarchy traversal** — `gp` parent (zoom if needed), `F` first
  child, `Tab` / `Shift+Tab` cycle siblings; ancestry breadcrumb in
  the status bar.
- **Jumplist** — `Ctrl+O` / `Ctrl+I` for vim-style viewport history.
- **Sub-graflis** — link any node to a deeper diagram in its own file;
  click through and return.

#### Visualization
- **Subgraph focus** — `B` fades elements not reachable from the
  selection, cycling direction (all → forward → backward); `Shift+B`
  toggles 1-hop vs unlimited depth.
- **Complexity heatmap** (`A`) colors nodes by connectivity to surface
  refactoring candidates.
- **Arrow dimming** (`,`) fades arrows for label-first reading.
- **Note dimming** (`Shift+N`) fades notes and their connector arrows
  to 8% opacity so the bare graph reads cleanly.
- **Minimap** (`M`) toggles a corner overview showing boxes, notes,
  and connector density.
- **Tools panel** (`\`) toggles the side panel; the *View* section
  also exposes the three view-toggles (notes, edges, complexity) as
  buttons.
- **Auto-layout** (`=`) lays out the selection or the whole diagram.

#### File format
- Plain-text `.grafli` v1 — line-oriented, one element per line, with
  `#` comments and a `#!grafli v1` header.
- **Triple-quoted note blocks** for multi-line text and notes
  containing quote characters; the serializer auto-promotes single-line
  notes that contain quotes.
- **External edit watching** — changes from your editor reload
  automatically.
- **Auto-save** — changes persist within 300 ms.

#### Export & sharing
- **Yank as PNG** (`Y`) — copy the diagram to the clipboard.
- **SVG export** (`Ctrl+E`) — clean vector output.
- **Buffers** — `Ctrl+K` to switch, `Ctrl+6` to toggle last, `Q` to
  close.

#### Tooling
- In-app **F1 cheat sheet** with live filter and a Text Annotations
  reference tab.
- **Documentation site** (MkDocs Material) at
  <https://grafli.mistergc.dev>.

### Requirements
- Python 3.12+
- PySide6 (Qt 6.7+)

[Unreleased]: https://github.com/MisterGC/grafli/compare/v0.9.0...HEAD
[0.9.0]: https://github.com/MisterGC/grafli/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/MisterGC/grafli/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/MisterGC/grafli/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/MisterGC/grafli/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/MisterGC/grafli/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/MisterGC/grafli/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/MisterGC/grafli/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/MisterGC/grafli/releases/tag/v0.2.0
[0.1.1]: https://github.com/MisterGC/grafli/releases/tag/v0.1.1
[0.1.0]: https://github.com/MisterGC/grafli/releases/tag/v0.1.0
