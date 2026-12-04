# GUI Guide

The main window is a small IDE for one kind of file: a `.fsc` script on the left, the figure it
produces on the right, and two docks that help you write and debug it. This page covers every
control in the window. If you have not drawn anything yet, work through [Getting
Started](Getting-Started) first.

## Starting the application

```bash
FigureItNow7                        # empty document
FigureItNow7 examples/butterfly.fsc # open the given scripts, one tab each
```

Every argument that names an existing file is opened in its own tab, in the order given; if none of
them exists, a single empty document is created instead.

## Window map

| Area | Contents |
| --- | --- |
| Menu bar | **File**, **Edit**, **Actions**, **Help** |
| Tool bar (**Main Tools**) | New, Open, Save, Draw, Export to PDF, Default Figure Configuration, Default Graph Configuration |
| Document tabs | One tab per script. A `*` after the name means unsaved changes. |
| Split tab content | Script editor on the left, figure panel on the right, with a draggable splitter |
| Dock **System Function List** (left) | Built-in function browser |
| Dock **Compiler Output** (bottom) | Diagnostics of the last draw |
| Window title | `<file>[*] - FigureItNow` |

Both docks can be dragged to the other side or hidden from their title bar; the System Function
List allows the left and right areas, the Compiler Output the bottom and top areas.

### Menus and shortcuts

| Menu | Entry | Shortcut | What it does |
| --- | --- | --- | --- |
| File | New | `Ctrl+N` | New empty document in a new tab |
| File | Open … | `Ctrl+O` | Open a `.fsc` file (filter `FigureItNow Script (*.fsc)`) |
| File | Save | `Ctrl+S` | Save the current document; unnamed documents ask for a path |
| File | Save As … | | Save under a new path |
| File | Print | `Ctrl+P` | Print the *script text* (with preview) |
| File | Close | | Close the current tab, asking to save unsaved changes |
| File | Quit | | Close the window, asking for every unsaved document |
| Edit | Undo / Redo | `Ctrl+Z` / `Ctrl+Y` | Editor undo and redo |
| Edit | Cut / Copy / Paste | `Ctrl+X` / `Ctrl+C` / `Ctrl+V` | Text clipboard |
| Edit | Default Figure Configuration | | Style defaults for new figures |
| Edit | Default Graph Configuration | | Panel, axis and transform defaults |
| Actions | Draw | `F5` | Run the current script and render it |
| Actions | Export to Image … | | Raster export in the chosen format |
| Actions | Export to PDF … | | Vector PDF export |
| Actions | Export to SVG … | | Vector SVG export |
| Actions | Copy Figure | `Ctrl+Alt+C` | Put the figure on the clipboard as a PNG *and* as SVG |
| Actions | Print Figure | `Ctrl+Alt+P` | Print the figure (with preview) |
| Help | Script Language Manual | | Open the online language manual |
| Help | Wiki | `F1` | Open this wiki |
| Help | Language ▸ | | Switch the UI language |
| Help | About | | Version, git revision, Qt version and licence |

Closing a modified document asks *"<file> is not saved. Save it?"* with **Yes / No / Cancel**.

## Drawing

`F5` (or **Actions → Draw**) does three things, in this order:

1. Copies the current **Default Figure Configuration** and **Default Graph Configuration** into the
   document, so every draw starts from the same style.
2. Lexes, parses, compiles and executes the whole editor text.
3. Replaces the scene content with the resulting figure objects.

Each draw replaces the previous figure; nothing accumulates on the panel. A run that succeeds but
produces no figure object at all (for example a script containing only `clear_fig();`) leaves the
panel blank. To keep a result, export it before drawing again.

A script can override the effective style for its own run with `write_fig_config` /
`write_graph_config`; the defaults in the dialogs are the starting point, not a limit.

## Compiler Output dock

Diagnostics are appended to this pane **while** the script runs, one line per entry:

```
<Error> Execute [12:7] (Dummy) Cannot find variable.
<Warning> Compile [3:0] (ExpectedToken) Statement is not terminated by ';'.
```

* The line shows the severity (`Error`, `Warning`, `Info`, `Debug`), the stage (`Lex`, `Compile` or
  `Execute`), the `[row:column]` position, a diagnostic code name (`ExpectedToken`,
  `StructureMismatch`, …) and the message. Execution-time entries carry the generic code `Dummy`,
  because they are produced from a message and a position only.
* The pane is **not** cleared between draws, so old lines stay until you clear it yourself; the
  newest entries are at the bottom.
* It is never raised automatically, so keep it visible while you iterate.
* Warnings do not stop the draw. A compile or runtime error aborts it, and because the figure is
  only painted after a successful run, the panel keeps the previous figure.
* Some failures are silent by design: a `goto` that cannot be resolved, for example, aborts the run
  without producing a diagnostic line at all.

## System Function List dock

The tree is grouped by category (Figuring, Plotting, Matrix, String, Mathematics, System, File).
Selecting an entry shows its type, category, prototype and description in the pane underneath.
**Activating** an entry (double-click or `Enter`) inserts its prototype — with the parameter names —
at the editor cursor.

The categories and descriptions are the same metadata the [Built-in Functions](Builtin-Functions)
page is generated from, so the list always matches what the interpreter accepts.

## Script editor

* Plain-text editor with syntax highlighting for keywords (`if`, `elif`, `else`, `for`, `while`,
  `continue`, `break`, `return`, `exit`, `goto`, `var`), a fixed list of frequently used built-ins
  and constants (`clear_fig`, `axis`, `plot_*`, `sin`, `PI`, …), numbers, strings, comments and
  brackets.
* `Tab` indents, `Ctrl+Z` / `Ctrl+Y` undo and redo, and the usual clipboard shortcuts.
* The tab title and window title gain a `*` while the document has unsaved changes.
* The font comes from the highlighter configuration (Consolas by default), so scripts keep the same
  look on every machine.

## Figure panel

The panel draws the figure container produced by the last `F5`. It shares the tab with its script,
so switching tabs switches both the code and the picture. Raster, PDF and SVG exports all render the
same figure container, which is why the exported result matches the panel exactly.

Zooming and panning of this panel, and of the script editor, are not available yet — they are
tracked in issue #9 (editor zoom), #10 (figure zoom) and #11 (status bar with zoom and document
information).

## Default Figure Configuration

**Edit → Default Figure Configuration** stores a `finFigureConfig` used by every draw of every
document:

| Group | Fields |
| --- | --- |
| Border Pen | border colour, dot size (two decimals), start arrow type (`none`/`triangle`), start arrow size and angle, end arrow type, end arrow size and angle |
| Filling Brush | fill colour |
| Text and Font | font family, font size, bold, italic, font colour |

The arrow settings apply to figures that draw line segments (`line` and `polyline`); `line3d` uses
the border pen only. The font settings apply to `draw_text`, `draw_pinned_text`, the axis labels and
the axis titles. Every field is also reachable from a script through `read_fig_config` /
`write_fig_config`; see [Figure and Graph Configuration](Configuration-Files).

## Default Graph Configuration

**Edit → Default Graph Configuration** edits the `finGraphConfig`, that is the coordinate system
behind every figure:

| Group | Fields |
| --- | --- |
| Panel | background colour, width and height in pixels, origin point in pixels, and two "keep the ratio" locks |
| Axis | axis unit size (pixels per script unit), Z-axis ratio and Z-axis angle (the 3D viewing angle) |
| Transformation | `None`, `Rectangle` or `Affine`; Rectangle exposes an X/Y zoom; Affine exposes an ordered action list built from `Rotate`, `Scale` and `Translate` |

The panel size also decides the size of a raster export and the page size of a PDF export, so set it
before exporting if the default does not fit. Every field is also reachable from a script — see
[Figure and Graph Configuration](Configuration-Files).

Both dialogs apply immediately to every open document; they do not modify the saved `.fsc` files.

## Export, copy and print

| Command | Output |
| --- | --- |
| Export to Image … | PNG, JPEG, BMP, PPM, TIFF, XBM, XPM — written at the panel pixel size |
| Export to PDF … | One page sized from the panel pixel size, no margins, vector paths |
| Export to SVG … | Vector output whose `viewBox` is the panel rectangle |
| Copy Figure | Clipboard gets the raster image as PNG and, where supported, the SVG source |
| Print Figure | Print preview, then print the figure |

Exporting uses the figure from the **last draw**, not the current editor text. If nothing has been
drawn yet, a confirmation dialog offers to continue anyway. The file dialog starts in the script's
directory and remembers the last directory you used.

## UI language

**Help → Language** switches the interface between *System Default*, English, Simplified Chinese,
Traditional Chinese and Japanese, with no restart. Menu entries keep their native names, and the
System Function List and window titles are re-translated along with the rest of the window.

The choice is stored in the application INI file:

| Platform | File |
| --- | --- |
| Windows | `%APPDATA%\FigureItNow\FigureItNow7.ini` |
| Linux | `~/.config/FigureItNow/FigureItNow7.ini` |

The key is `ui/language` with a locale code such as `zh_CN`; removing the value (or choosing *System
Default*) makes the application follow the system locale again. The same setting also localises the
messages printed in console mode.

## See also

* [Getting Started](Getting-Started) — first figure, install, build
* [Command Line](Command-Line) — the headless equivalent of this window
* [Script Language](Script-Language) — what the editor accepts
* [Built-in Functions](Builtin-Functions) — the reference behind the System Function List dock
