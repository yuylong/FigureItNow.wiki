# Getting Started

This page takes you from nothing to a rendered figure, then shows how to export it and how to run
the same script without the window.

## 1. Get the application

### Option A: Windows installer

Recent releases publish a self-contained installer:

1. Open the [latest release](https://github.com/yuylong/FigureItNow/releases/latest).
2. Download `FigureItNow7-<version>-win64-setup.exe`.
3. Run it. The wizard installs under `Program Files` and creates Start menu and desktop shortcuts,
   so installing and uninstalling both need administrator rights.

No Qt installation is required: the Qt runtime is bundled by the installer. On Linux and macOS,
build from source with Option B.

### Option B: build from source

Requirements:

| Requirement | Notes |
| --- | --- |
| Qt 6 | Modules `Core`, `Widgets`, `Svg`, `PrintSupport`, `LinguistTools`. |
| C++17 compiler | On Windows only MinGW-w64 (GCC) is supported; MSVC and clang-cl are rejected at configure time. |
| CMake | 3.21 or newer. |

The commands below are run in the `FigureItNow7/` directory, which holds `CMakeLists.txt`.

**Windows (MinGW)**

```powershell
cmake --preset windows-mingw
cmake --build --preset windows-mingw --parallel 4
```

**Linux or macOS**

```bash
cmake --preset linux        # or: --preset macos
cmake --build --preset linux --parallel 4
```

`CMakePresets.json` only fixes the generator and the build directory. Qt and its matching MinGW are
located by `cmake/FindBuildEnv.cmake`, which probes `QTDIR`, `Qt6_DIR` and the usual installation
roots and picks the newest Qt it finds. If Qt lives elsewhere, point the configure step at it:

```bash
cmake --preset linux -DCMAKE_PREFIX_PATH=/path/to/Qt/6.12.0/gcc_64
```

The executable is written to `build/FigureItNow7.exe` on Windows, or `build/FigureItNow7`
elsewhere. In VS Code, the generated `.vscode/launch.json` makes `F5` build and run with the same
Qt and MinGW that the command line uses (pass `-DFIN_GENERATE_VSCODE_CONFIG=OFF` to skip generating
those files).

## 2. Draw the first figure

Start the application with no arguments, press `Ctrl+N` for a new script, and replace the content
with the butterfly example:

```c
clear_fig();
axis();

plot_parametric(-6 * PI, 6 * PI, "parm_butterfly");
```

Press `F5` (or **Actions → Draw**). The panel shows a butterfly curve with a coordinate system.

What the three lines do:

| Line | Meaning |
| --- | --- |
| `clear_fig();` | Removes every figure object, so the script always starts from an empty panel. |
| `axis();` | Adds the axes. Its eight parameters are all optional; `axis()` picks steps, titles `x`/`y` and the ranges automatically. |
| `plot_parametric(-6 * PI, 6 * PI, "parm_butterfly");` | Samples the **built-in function named by the string** `parm_butterfly` from `-6π` to `6π` and draws the result. `PI` is a built-in constant. |

The same script lives in `examples/butterfly.fsc`. The other files in `examples/` each demonstrate
one group of features; `examples/README.md` indexes them.

## 3. Tour of the window

| Area | What it gives you |
| --- | --- |
| Document tabs | One tab per open script (`Ctrl+N`, `Ctrl+O`, `Ctrl+S`; **File → Close** closes the current tab). |
| Script editor | Syntax highlighting, undo/redo, cut/copy/paste, with the editor font taken from the built-in highlighter configuration. |
| Figure panel | The rendered result of the last draw, shown in the same tab as its script. |
| System function list dock | Every built-in, grouped by category. Selecting an entry shows its prototype and description; activating it inserts the prototype at the cursor. |
| Compiler output dock | Warnings and errors, with script positions. |
| Menu **Actions** | `Draw` (`F5`), `Export to Image`, `Export to PDF`, `Export to SVG`, `Copy Figure` (`Ctrl+Alt+C`), `Print Figure` (`Ctrl+Alt+P`). |
| Menu **Edit** | `Default Figure Configuration` (line, fill, font, arrow styles) and `Default Graph Configuration` (panel size, origin, unit size, axis rotation and the coordinate transform). |
| Menu **Help → Language** | Switch the UI language: system default, English, Simplified Chinese, Traditional Chinese, Japanese. `F1` opens this wiki. |

Both configuration dialogs edit the **default** style used for new figures; a script can override
the same settings at run time with `write_fig_config` / `write_graph_config`.

## 4. Export the figure

**Actions → Export to Image / PDF / SVG**, or `Copy Figure` to put the result on the clipboard.

| Format | Notes |
| --- | --- |
| PDF | Vector output, page size derived from the panel size. |
| SVG | Vector output, view box derived from the panel size. |
| PNG, JPEG, BMP, PPM, TIFF, XBM, XPM | Raster output at the panel resolution. |

## 5. Run a script without the window

Add `-c` (or `--console`) to render one or more scripts and exit:

```bash
FigureItNow7 -c examples/butterfly.fsc
FigureItNow7 -c --input examples/butterfly.fsc --output-type SVG
```

| Option | Description |
| --- | --- |
| `-c`, `--console` | Console mode: no window. |
| `-i`, `--input <file>` | Add a script to render. A bare file name works the same way. |
| `-t`, `--output-type <type>` | `PDF` (default), `SVG`, `PNG`, `JPG`/`JPEG`, `BMP`, `PPM`, `TIFF`, `XBM`, `XPM`. |

The output is written next to the input file, named after it plus the format suffix:
`examples/butterfly.fsc` becomes `examples/butterfly.fsc.pdf`. A script that fails to compile or run
is reported on the error output and skipped; the remaining scripts are still rendered.

File functions such as `load_image` and `load_numerical_csv` resolve relative paths against the
directory of the **script file**, so an example keeps working no matter which directory the
application was started from.

## 6. If something goes wrong

| Symptom | Likely cause |
| --- | --- |
| `Qt6 was not found.` at configure time | Qt 6 is not on a probed path. Pass `-DCMAKE_PREFIX_PATH=<Qt kit>` or set `QTDIR`. |
| `Windows builds require MinGW-w64 GCC` | The selected compiler is MSVC or clang-cl. Configure with the MinGW kit that ships with Qt. |
| `The Qt6 installation at <path> is not a supported MinGW build` | That Qt kit was built for another compiler; install the MinGW build of Qt 6. |
| `lrelease` / translation errors with qmake | Use the CMake build; the qmake project is legacy only. |
| The console run produces no file | Check the error output; a compile or run error skips that script. |
| `Function name not found.` | The function is called before its definition has run. |
| `Invalid expression.` | Type mismatch, write-protected target (a constant, a function result) or an unsupported `+` operand order. |

## Next steps

* [GUI Guide](GUI-Guide) — every menu, dock and configuration dialog explained
* [Command Line](Command-Line) — batch rendering and the full option reference
* [Examples Cookbook](Examples-Cookbook) — runnable recipes for curves, data, matrices and 3D
* [FAQ and Troubleshooting](FAQ-and-Troubleshooting) — common errors and empty figures
* [Script Language](Script-Language) — how programs are structured
* [Language: Expressions and Operators](Language-Expressions-and-Operators) — operators and precedence
* [Language: Variables and Types](Language-Variables-and-Types) — declarations, types and scope
* [Built-in Functions](Builtin-Functions) — the complete function reference
* [Built-in Constants](Builtin-Constants) — constants such as `PI` and `E`
