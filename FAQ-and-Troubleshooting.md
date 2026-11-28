# FAQ and Troubleshooting

Short answers to the problems that come up most often. Messages quoted here are the **English**
originals; the text you see follows the UI language (see the note at the end).

## The application

### The build stops with a compiler error about MSVC or clang-cl

Windows builds use **MinGW-w64 GCC** only. `CMakeLists.txt` rejects MSVC and clang-cl at configure
time. Use the preset, which picks the MinGW that ships with the detected Qt:

```bash
cmake --preset windows-mingw
cmake --build --preset windows-mingw --parallel 4
```

### The executable exits immediately with 0xC0000135

That is Windows' "DLL not found" code: the Qt 6 runtime is not next to the binary. Either install
with the official installer (which deploys the DLLs), or start the binary with Qt's `bin` directory
on `PATH`, or run `windeployqt` on the build output.

### I passed a `.fsc` file but no window appears

`-c` / `--console` selects headless mode and does not create a window. Remove the switch to open the
GUI with the files.

### Where does FIN-7 store my settings?

Only the UI language. It lives in a Qt INI file (`ui/language`), on Windows
`%APPDATA%\FigureItNow\FigureItNow7.ini`. Figure and panel configuration is per run and is never
written to disk — see [Figure and Graph Configuration](Configuration-Files).

## The figure

### The panel is empty

Work through these in order:

1. **Look at the diagnostics.** In the GUI, the *Compiler Output* dock lists compile and run
   messages; in console mode they are on stderr. Any `Error` line means the script stopped at that
   point. See [Messages](#messages) below.
2. **Check the colours.** `border_color` and `fill_color` both transparent → nothing is visible.
   Setting `border_color` to the same colour as `background_color` hides outlines just as well.
3. **Check the coordinate range.** With the defaults the panel shows about `x ∈ [-8, 8]`,
   `y ∈ [-6, 6]`. A shape at `(100, 100)` is outside it.
4. **Check the plotted function name.** `plot_function(-6, 6, "mysin")` needs a function called
   `mysin` that is already defined; a typo aborts the run with `Execute function failed.`
5. **Check an implicit equation.** `plot_equation` only draws where the function crosses zero; a
   function with the same sign over the whole rectangle produces nothing.

An empty script is not an error: it renders a blank panel and reports success.

### Part of the figure is missing

Objects outside the panel rectangle are not clipped into view and there is no auto-fit. Either move
the shape, lower `unit_size` (more units fit on the panel), or enlarge `panel_size`.

### Draw keeps the old figure

`Draw` does not empty the editor's figure container; every run appends to the objects already there.
After editing the script you therefore see the old drawing **and** the new one. Remove the old
objects explicitly at the top of the script:

```c
clear_fig();
```

`clear_fig()` removes objects only. The current style and panel configuration survive it, so the
rest of the script behaves as before.

### The axes are missing

* `axis()` was not called, or
* `border_color` was transparent when `axis()` ran. `axis()` copies the style at call time, like
  every other object:

```c
write_fig_config("border_color", named_color("black"));
axis();                                  // axes use the black border pen
```

* The script's origin is outside the panel, so the axes are drawn outside it. Check
  `origin_point_x`, `origin_point_y` against `panel_width`, `panel_height`.

### Dots are squares, not circles

`draw_dot(x, y)` draws a **square** whose side is `dot_size` and whose fill is `border_color`. The
round form is only used when the border pen has a round cap, and no built-in sets that cap style.
For a circular marker of radius `r`, draw a tiny filled circle instead:

```c
write_fig_config("border_color", named_color("transparent"));
write_fig_config("fill_color", named_color("red"));
circle(2, 1, 0.08);
```

### My text is invisible or the wrong size

* `font_color` is the glyph colour. Text drawn with `font_color` equal to the background colour
  disappears.
* `axis()` labels use the same `font_*` settings.
* A non-positive `font_size` is rejected by Qt (it prints `QFont::setPointSizeF: Point size <= 0`
  and keeps the previous size); `dot_size` handles the same input very differently — see
  [Crashes](#crashes-and-aborted-runs).

### A plotted curve is jagged or stops early

The plotters sample a fixed number of points over the interval, so the sampling density depends on
the interval, not on `unit_size`. Shorten the plotted range to get more samples per unit. A sample
that evaluates to `inf` or `nan` (for example `0 / 0`) produces no point: the function plotters skip
it, `plot_stream` breaks the line there, and `plot_line` jumps straight across the gap.

### Colours differ slightly from what I set

Colours are 8-bit per channel. Writing `0.5` and reading it back gives about `0.500008`; two colours
set from the same value always compare equal, but a hand-computed `0.5` may not.

## Messages

Diagnostics have a fixed shape, for example:

```text
<Error> Execute [12:7] (Dummy) Cannot find variable.
<Warning> Compile [3:0] (ExpectedToken) Statement is not terminated by ';'.
```

The line shows the severity (`Error`, `Warning`, `Info`, `Debug`), the stage (`Lex`, `Compile` or
`Execute`), the **0-based** `[row:column]` position, a diagnostic code and the message. Compile-stage
messages stop the run before anything is drawn; execute-stage messages stop it at the offending
statement, leaving earlier objects on the panel. The GUI shows the same lines in the Compiler Output
dock (see [GUI Guide](GUI-Guide#compiler-output-dock)).

### Compile-stage messages

| Message | Cause | Fix |
| --- | --- | --- |
| `Statement is not terminated by ';'.` | A statement is missing `;`. At the **end of the script** this is only a warning and the script still runs; inside the script it is an error. | Add the `;`. |
| `No matching right bracket for (` / `No matching left bracket for )` / `Mismatched bracket: …` | Unbalanced `()`, `[]` or `{}`. | Balance them. |
| `for head must contain exactly three sub-nodes.` | `for (init; cond; step)` has an empty part: `for (;;)`, `for (i = 0; i < 3;)`, `for (;i<3;i++)`. | Supply all three parts. |
| `if/elif/while head must contain exactly one sub-node.` | Empty or malformed condition. | Give a single expression. |
| `elif/else must follow a branch.` | `elif`/`else` without a matching `if`. | Fix the structure; remember `else if` is not valid — write `elif`. |
| `Function body must be a statement flower bracket.` | A definition without a `{ … }` body. | Add the body. |
| `goto target must be a variable.` | `goto` followed by something other than a name. | `goto label;` |

### Run-stage messages

| Message | Cause | Fix |
| --- | --- | --- |
| `Cannot find variable.` | A name is used before `var`, or a parameter was never passed. | Declare it first. |
| `Variable has already existed.` | Two `var` declarations of the same name in one scope. | Declare once. |
| `Invalid expression.` | Type mismatch, for example `1 + "x"`. | Convert explicitly; `"x" + 1` works, `1 + "x"` does not. |
| `Function name not found.` | Calling a function before its definition has run. | Move the definition above the first call. |
| `Function is redefined.` | Two definitions with the same name. | Rename one. |
| `Execute function failed.` | A built-in rejected the call: unknown configuration key, wrong value type, missing required argument, unreadable file, or an unknown function name passed to a plotter. | See the next question. |
| `Unrecognized symbol.` | The parser accepted the statement but the runtime cannot execute the resulting node — commonly after a malformed `else if` or a declaration that lost its `;`. | Rewrite it in the supported form. |
| `No jumping target is found.` | `goto` to a label that is not in scope. | Define the label in an enclosing statement list. |
| `Cannot recognize the branch condition.` / `Unrecognized loop head.` | A condition or loop head that parses but cannot be evaluated. | Simplify the expression. |

Some failures are quieter: an unreachable `goto`, a `break`/`continue` outside a loop, or a label
inside a nested block can stop the script without a message (tracked as issue
[#24](https://github.com/yuylong/FigureItNow/issues/24)).

### "Execute function failed." — but which function?

The message replaces the underlying error code, so it is the same for every built-in failure. Check,
in this order:

* the **argument count** — a missing required argument (`draw_dot(1)`) fails, extra arguments are
  allowed (`draw_dot(1, 2, 3)` draws normally);
* the **argument types** — `draw_dot("a", 1)` fails; a colour must be an array from `named_color`,
  not a name string;
* the **configuration key** — key names are case-sensitive and must exist; see
  [Figure and Graph Configuration](Configuration-Files);
* the **resource** — `load_image`, `load_numerical_csv` and friends fail when the file cannot be
  read; paths are resolved against the script directory.

### `Invalid expression.` when I assign to a read result

`read_fig_config` and `read_graph_config` return a **write-protected** value:

```c
read_fig_config("dot_size") = 5;    // Invalid expression.
```

Use `write_fig_config` instead.

## Export

### The PDF page is the wrong size

The PDF page is derived from the panel size at 72 dpi: a `640 × 480` panel becomes
`8.89 × 6.67` inches. Set `panel_size` (or `panel_width`/`panel_height`) to control the page. SVG
exports use the same pixel size and view box; raster exports use the panel size in pixels.

### Export warns "No Figure on Panel"

The container holds no objects — usually because the script failed. Exporting anyway is allowed and
produces an empty page.

### Which image formats can I export?

PDF, SVG, PNG, JPEG, BMP, PPM, TIFF, XBM and XPM, both from the **File** menu and with `-t <TYPE>`
in console mode.

## Command line

### Exit code is 0 even though the script failed

`--console` always returns `0`. The per-file result is in the diagnostics on stderr (`Execute script
failed: …`, `Compile script failed: …`) and in the final successful/attempted count. A non-zero exit
code means the process was terminated — see [Crashes](#crashes-and-aborted-runs).

### My `print` output and the errors appear in the same stream

They do: `print` is implemented with Qt logging and writes to **stderr**, as do all diagnostics. If
you need them separately, redirect `2>` — but note that `print` is on that side.

### A failed file stops the batch

It does not. Each input file is compiled and rendered independently, and a failure is reported and
skipped; the remaining files are still processed. Each file also starts from a fresh figure
container, so configuration never leaks between files.

## Crashes and aborted runs

A few inputs throw an internal exception that the console and GUI do not catch. The process prints a
critical-level log line and terminates (`terminate called after throwing an instance of
'finException'`; on Windows the exit code is `3`) instead of skipping the file:

| Trigger | Message |
| --- | --- |
| `write_fig_config("dot_size", v)` with `v <= 0` | `Dot size must be positive.` |
| `write_fig_config("*_arrow_size", v)` with `v < 0` | `Arrow length cannot be negative.` |
| `write_fig_config("*_color", v)` with a non-array `v` | `Color variable must be a numeric array.` |
| `write_graph_config("rect_trans_zoom_x/y", v)` with `v <= 0` | `Axis zoom X must be positive` |
| `read_graph_config("affine_trans_act_type")` or `affine_trans_act_arg` while `transform` is `affine` | `Variable type is already set.` |
| `array_cut` / `vec_cut` called with something that is not an array | see issue [#25](https://github.com/yuylong/FigureItNow/issues/25) |

Validate the value in the script before writing it, for example `if (size > 0) { … }`, or pass
`abs(size)` where a non-negative value is needed.

## Messages are translated

Every message goes through Qt's translation layer, so the same failure reads differently depending
on the selected UI language (the samples in this wiki use the English originals). The level, phase
and position are language-independent; use them to match a message with this table.

To update the translations themselves, see `finUiLanguageManager` in
[Architecture](Architecture#ui-layer).

## Reporting a problem

Include the script (or a minimal version of it), the exact diagnostic line, the FIN-7 version from
**Help → About** (`$APP_VERSION` in a script), and whether the GUI or console mode was used. The
[issue tracker](https://github.com/yuylong/FigureItNow/issues) is the place to report it.

## See also

* [Figure and Graph Configuration](Configuration-Files) — keys, defaults and value formats
* [Command Line](Command-Line) — the console switches and output naming rules
* [GUI Guide](GUI-Guide) — the Compiler Output dock and the export commands
* [Language: Variables and Types](Language-Variables-and-Types) — declarations, scope and conversions
* [Language: Control Flow](Language-Control-Flow) — `for`/`while`/`goto` rules
