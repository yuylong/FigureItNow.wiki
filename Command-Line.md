# Command Line

Adding `-c` (or `--console`) turns FigureItNow into a batch renderer: it opens no window, runs every
script you list, writes one output file per script and exits. This is the mode to use from build
scripts, CI jobs or a shell loop.

```bash
FigureItNow7 -c examples/butterfly.fsc
FigureItNow7 -c --input examples/butterfly.fsc --output-type SVG
FigureItNow7 -c examples/a.fsc examples/b.fsc -t PNG
```

## Options

| Option | Argument | Description |
| --- | --- | --- |
| `-c`, `--console` | — | Run without a window. Without it the same file list is opened in the GUI instead. |
| `-i`, `--input <file>` | one file | Add a script to render. |
| `-t`, `--output-type <type>` | one type | Output format; default `PDF`. |

Rules that follow from the parser:

* Any argument that is not one of the options above is treated as an **input file name**, so
  `FigureItNow7 -c a.fsc b.fsc` is the same as `-i a.fsc -i b.fsc`.
* `-c` can appear anywhere and only selects the mode; it is not a separator.
* `-i` and `-t` consume exactly one argument. Repeating them is allowed; the last `-t` wins.
* There is no `--help` or `--version` flag — such a token is treated as a file name and reported as
  "Cannot open file".
* These are the *only* switches. Everything else that controls the picture (panel size, colours,
  coordinate transform) belongs in the script as `write_graph_config` / `write_fig_config` calls.

## Output formats and file names

`--output-type` accepts, ignoring case:

| Value | Output |
| --- | --- |
| `PDF` (default) | Vector PDF, one page sized from the panel pixel size at 72 dpi, no margins |
| `SVG` | Vector SVG, `viewBox` = panel rectangle |
| `PNG`, `JPG`, `JPEG`, `BMP`, `PPM`, `TIFF`, `XBM`, `XPM` | Raster image at the panel pixel size |

The output is written **next to the input file**, named `<input>.<extension>` — the input file keeps
its own extension, so nothing is ever overwritten by accident:

| Input | `-t` | Output |
| --- | --- | --- |
| `examples/butterfly.fsc` | (default) | `examples/butterfly.fsc.pdf` |
| `examples/butterfly.fsc` | `SVG` | `examples/butterfly.fsc.svg` |
| `examples/butterfly.fsc` | `PNG` | `examples/butterfly.fsc.png` |
| `examples/butterfly.fsc` | `JPEG` | `examples/butterfly.fsc.jpeg` |

The raster case uses the type name lowercased, which is why `JPEG` produces `.jpeg` and `JPG`
produces `.jpg`. If a file with that name already exists it is replaced.

Any other type string is rejected before anything is rendered:

```
The output type is not supported!
```

## What happens to each script

Every input file is handled on its own, in the order given:

1. The file is opened (`Cannot open file: <name>` and the file is skipped if it is not readable).
2. It is compiled. Compile warnings are printed and the file continues; compile **errors** print the
   diagnostics and skip the file.
3. It is executed. A runtime error prints the diagnostics and skips the file.
4. The figure container is drawn into the requested device and written to the output path.

A failure never aborts the run: the remaining files are still rendered, and a summary line closes
the run (text below translated to English for readability):

```
Input file count: 3
Output type: PNG
Figure OK: C:\plots\ok1.fsc.png
<Warning> Compile [2:0] (ExpectedToken) Statement is not terminated by ';'.
<Error> Execute [1:1] (Dummy) Cannot find variable.
Execute script failed: C:\plots\broken.fsc
Figure OK: C:\plots\ok2.fsc.png
Successful Count: 2
```

If no input files were collected at all, the run reports `No file to handle!`.

The process **always exits with status 0**, even when every script failed — parse
`Successful Count` or check that the output files exist if you need a machine-readable verdict.

## Streams and encoding

* Every message goes through the Qt message handler, which writes to **standard error** — the
  progress lines above included, and also `print()` output from the script. Do not expect anything on
  standard output.
* On Windows the console code page is switched to UTF-8 and messages are written as UTF-8 bytes, so
  redirected logs stay readable; decode them as UTF-8.
* Diagnostic lines use the same `<Level> <Stage> [row:column] (Code) message` layout as the GUI's
  Compiler Output dock; see [GUI Guide](GUI-Guide#compiler-output-dock).
* Messages are translated according to the saved UI language, so a machine whose language is
  Chinese prints Chinese progress lines. Set the language in the GUI, or delete the `ui/language`
  value explained in [GUI Guide](GUI-Guide#ui-language) for English.

## Things that behave differently than you might expect

* **Relative paths inside a script** (`load_image`, `load_numerical_csv`, `save_*_csv`) are resolved
  against the **script's own directory**, not the current working directory. An example folder can
  therefore be rendered from anywhere.
* **Configuration** always starts from the built-in defaults. Changes made in the GUI's configuration
  dialogs are runtime state and are not persisted, so console output uses the same defaults unless
  the script calls `write_fig_config` / `write_graph_config`.
* **The panel** is created from the graph configuration in the script, so the export size is
  whatever the script (or the defaults) says — there is no `--width`/`--height` switch.
* **Headless Linux**: console mode still creates a `QApplication`, so a host without a display needs
  a platform plugin, for example `QT_QPA_PLATFORM=offscreen`.

## Batch recipes

Render every example in a directory (PowerShell):

```powershell
Get-ChildItem examples\*.fsc | ForEach-Object {
    & .\FigureItNow7.exe -c $_.FullName -t SVG
}
```

Render the same script in several formats (bash):

```bash
for type in PDF SVG PNG; do
    FigureItNow7 -c --input examples/butterfly.fsc --output-type "$type"
done
```

Fail a build when a script does not render (the exit code cannot help, the output file can):

```bash
FigureItNow7 -c docs/plots/curves.fsc -t SVG 2> curves.log
test -s docs/plots/curves.fsc.svg || { cat curves.log; exit 1; }
```

## See also

* [GUI Guide](GUI-Guide) — the same pipeline with a window
* [Getting Started](Getting-Started) — install, build, first figure
* [Built-in Functions](Builtin-Functions) — `print*`, `load_*`, `save_*`, `write_*_config`
* [Script Language](Script-Language) — what a script may contain
