# Architecture

FIN-7 is a Qt 6 desktop application built around a small language for drawing mathematical figures.
A script is tokenised, parsed into a syntax tree, executed by a tree-walking interpreter, and the
resulting figure objects are converted into pixel paths and painted. The same pipeline serves the GUI
and the headless console.

The source is flat: every module is a pair of `.h` / `.cpp` files in `FigureItNow7/`. There is no
`src/` directory, no test suite and no linter; a clean build is the correctness signal.

## Pipeline at a glance

```text
 .fsc text  (editor tab or a file given to -c)
    │
    ▼
 finLexReader ──────────► finLexNode tokens (type, operator, row/column)
    │
    ▼
 finSyntaxReader ───────► finSyntaxTree of finSyntaxNode (program, statements, expressions)
    │   finSyntaxErrorList / finSyntaxErrorDump   diagnostics
    ▼
 finExecCompiler ───────► thin adapter: text → tree, diagnostics funnel
    │
    ▼
 finExecMachine::execute()   tree-walking interpreter
    │   finExecEnvironment   frame chain; static root environment
    │   finExecFunction      TP_USER (script body) / TP_SYSTEM (C++ callback)
    │   finExecVariable      NIL / number / string / image / array / link
    │   finExecFlowControl   return value + break/continue/return/exit signals
    │   finExecOperartorCalc operator evaluation
    │
    ▼
 finFigureContainer ─────► owned finFigureObject list + current fig/graph configuration
    │
    ▼
 finGraphPanelBase ──────► converts each object to finFigurePath (QPainterPath + pen + brush [+ pixmap])
    │   finGraphConfig / finGraphTrans   script coordinates → panel pixels
    │
    ▼
 QGraphicsScene  ·  QPdfWriter  ·  QSvgGenerator  ·  QImage  ·  QPrinter
```

## Stage by stage

| Stage | Main files | Responsibility |
| --- | --- | --- |
| Lexing | `finLexNode.*`, `finLexReader.*` | Turn text into tokens, keeping row/column for diagnostics. |
| Parsing | `finSyntaxNode.*`, `finSyntaxReader.*`, `finSyntaxTree.*` | Build the syntax tree; report syntax errors and warnings. |
| Diagnostics | `finSyntaxError*`, `finSyntaxErrorList.*`, `finSyntaxErrorDump*` | One shared, ordered list for compile and run messages; two dump sinks (plain text, GUI). |
| Compilation | `finExecCompiler.*` | Store the script text, drive the parser, own the resulting tree. |
| Execution | `finExecMachine.*` | Walk the tree, evaluate expressions, run statements. |
| Runtime state | `finExecEnvironment.*`, `finExecVariable.*`, `finExecVariableSysvar.*`, `finExecFunction.*`, `finExecFlowControl.*`, `finExecAlg.*`, `finExecOperartorCalc.*` | Frames, values, functions, jumps, numeric helpers, operators. |
| Built-ins | `finExecFuncMath/Matrix/String/File/System/Figuring/Plot.cpp` | The 114 system functions, registered in static tables. |
| Figure model | `finFigureObject.*`, `finFigureContainer.*`, `finFigureConfig.*`, `finFigureArrow.*`, `finFigurePath.*`, `finFigurePoint3D.*`, `finFigureAlg.*` | Drawn primitives, their style, and their pixel-path representation. |
| Coordinate system | `finGraphConfig.*`, `finGraphTrans.*` | Panel size, origin, unit, optional transform, script→pixel mapping. |
| Rendering | `finGraphPanelBase/Painter/Scene/Widget.*` | Convert figures to paths and paint them on a target surface. |
| Plotting | `finPlotFunction.*`, `finPlotPolar.*`, `finPlotParametric.*`, `finPlotEquation2D.*`, `finPlotDots.*` | Sample a function into a point list and emit polyline/dot objects. |
| UI | `MainWindow.*`, `finUiScriptEditor.*`, `finUiFigureWidget.*`, `finUi*Dlg.*`, `finUiSyntaxHighlighter.*`, `finUiSysFuncList.*`, `finUiLanguageManager.*` | Tabs, menus, dialogs, highlighting, translations. |
| Console | `main.cpp`, `finUiCommandLine.*` | Argument parsing and batch rendering. |
| Build metadata | `cmake/BuildVersion.cmake`, `cmake/FindBuildEnv.cmake`, `cmake/VscodeConfig.cmake` | Version stamping, toolchain discovery, generated editor config. |

### Lexer

`finLexReader` produces `finLexNode` values. Tokens are classified by `finLexNode::Type`
(`TP_DECIMAL`, `TP_STRING`, `TP_OPERATOR`, `TP_NOTE`, `TP_VARIABLE`, `TP_KEYWORD`) and operators by
`finLexNode::Operator`, where every operator has a distinct enum value — including the intentionally
paired ones (`~` bitwise not vs `~~` logical not, `&` vs `&&`, `$` vs `$$`).

### Parser

`finSyntaxReader` is a hand-written recursive-descent parser. **Operator precedence is encoded by the
recursion order, not stored in the tree**, so a new operator has to be taught to the parser (see
[Extension points](#extension-points)). The result is a `finSyntaxTree` whose nodes are classified by
`finSyntaxNode::Type`: `TP_PROGRAM`, `TP_STATEMENT`, `TP_DECLARE`, `TP_FUNCTION`, `TP_BRANCH`,
`TP_LOOP`, `TP_LABEL`, `TP_JUMP`, `TP_EXPRESS`, `TP_SINGLE`.

`finSyntaxOptimzer` is an AST peephole pass that exists in the tree and is listed in the build files,
but **nothing in the execution path calls it**; the tree that runs is exactly the one the parser
produced.

### Compiler adapter

Despite its name, `finExecCompiler` does no type checking and no lowering. It stores the script text,
drives `finSyntaxReader` to completion, exposes the resulting tree, and forwards the shared diagnostic
list. Types are resolved dynamically during execution.

### Execution machine

`finExecMachine` owns the compiled tree, the base environment and the figure container:

* `initEnvironmentFromRoot()` builds a child of the process-wide root environment;
* `compile()` parses and returns an error code;
* `execute()` calls `instantExecute()` on the root node, which dispatches on `finSyntaxNode::Type`.

`finExecEnvironment` is a frame in a parent-linked chain, holding variables and user functions. The
static `_rootEnv` is created lazily by `finExecEnvironment::getRootEnvironment()`; it installs the
system variables (`finExecVariableSysvar`) and the system functions (`finExecFunction`) once per
process. `findVariable()` walks the chain, which is how a nested block sees its enclosing variables.

`finExecFunction` is either `TP_USER` (a syntax node to execute) or `TP_SYSTEM` (a C++ callback of
type `finFunctionCall`). `finExecFlowControl` carries the return value and the
break/continue/return/exit signal out of nested statements. `finExecOperartorCalc` implements all
binary, unary and postfix operators. `finExecAlg` holds the numerical and array helpers.

### Runtime data model

`finExecVariable::Type` is a *different* hierarchy from the lexer types:
`TP_NULL` (NIL), `TP_NUMERIC`, `TP_STRING`, `TP_IMAGE`, `TP_ARRAY`, and the internal `TP_LINK`. A
link is how parameters are passed by reference: a parameter variable points at the caller's
variable, so assigning to it changes the caller's value. Arrays are recursive: every element is a
`finExecVariable`, so an array can hold arrays (this is how matrices and colours are represented).

### Figure model

`finFigureObject` is the base of `finFigureObjectDot`, `Line`, `Polyline`, `Rect`, `Polygon`,
`Ellipse`, `Text`, `Image`, `Axis` and `Line3D`. Each object carries **its own copy** of the figure
configuration, taken when it is appended to the container.

Objects convert themselves into one or more `finFigurePath` values via
`getPixelFigurePath(pathlist, cfg)`. A `finFigurePath` holds a `QPainterPath` and the pen/brush that
paint it, and optionally a positioned `QPixmap` (images).

`finFigureContainer` owns the objects and the two configuration objects (current figure style, graph
settings). `clear_fig()` deletes the objects, not the configuration.

### Rendering

`finGraphPanelBase::setFigureContainer()` walks the container and asks each figure for its pixel
paths using a copy of the container's graph configuration.

| Subclass | Target |
| --- | --- |
| `finGraphPanelScene` | A `QGraphicsScene`; removes the previous items first, then adds one item per path. Used by the GUI tab. |
| `finGraphPanelPainter` | A borrowed `QPainter`. |
| `finGraphPanelWidget` | A borrowed `QPaintDevice`; creates its own `QPainter` inside `draw()`. Used for PDF, SVG, images and printing. |

Script coordinates become pixels in `finGraphConfig::transformPixelPoint()`: optional transform
first, then y is negated (script y points up), then multiplied by `unit_size` and shifted by
`origin_point`. `finGraphTransRect` provides per-axis zoom and `finGraphTransAffine` an ordered
rotate/scale/translate list, both merged into a matrix with an inverse for round-tripping.

## Front ends

### UI layer

`main.cpp` decides between `_guiMain()` and `_consoleMain()` by looking for `-c` / `--console`.
The GUI path creates a `MainWindow`, opens any existing file arguments as tabs, and enters the Qt
event loop.

`MainWindow` owns the menus, the two configuration dialogs and the *default* `finFigureConfig` /
`finGraphConfig`. `finUiScriptEditor` is one tab: it owns the `finExecMachine`, the
`finFigureContainer`, a `finGraphPanelScene` and a `QGraphicsScene`, plus the syntax highlighter and
the Compiler Output sink. **Draw** runs this sequence:

```text
MainWindow::on_actDraw_triggered()
  → clone the dialog configuration into the tab's container
  → finUiScriptEditor::drawOnPanel()
      → machine.setScriptCode(...) / setScriptFilePath(...)
      → machine.compile()
      → machine.execute()
      → scenePainter.setFigureContainer(...)
      → scenePainter.draw()
```

Exports reuse the same container with `finGraphPanelWidget`: PDF through `QPdfWriter` at 72 dpi
(page size derived from the panel in pixels), SVG through `QSvgGenerator`, images through a
`QImage`, and printing through `QPrinter`.

`finUiLanguageManager` owns the translators and the persisted choice (`ui/language` in the
application INI). Runtime switching relies on `QEvent::LanguageChange`, so each widget with its own
`.ui` file must call `retranslateUi()` from `changeEvent()`.

### Console front end

`finUiCommandLine` parses the switches, then processes each input file independently: a fresh
`finFigureContainer` and a fresh `finExecMachine` per file, compile, execute, and dispatch to the
requested output writer. Diagnostics go through Qt logging (stderr) and a failing file is skipped
without stopping the batch. `_consoleMain()` always returns `0`; a non-zero process exit means the
process aborted.

## Extension points

### Add a built-in function

1. Write a function with the `finFunctionCall` signature:

```cpp
static finErrorCode _sysfunc_my_func(finExecFunction *self, finExecEnvironment *env,
                                     finExecMachine *machine, finExecFlowControl *flowctl)
{
    finExecVariable *arg = finExecVariable::transLinkTarget(env->findVariable("arg"));
    if ( arg == nullptr )
        return finErrorKits::EC_NOT_FOUND;

    finExecVariable *result = new finExecVariable();
    // ... fill result from arg ...
    result->setWriteProtected();
    result->clearLeftValue();

    flowctl->setFlowNext();
    flowctl->setReturnVariable(result);
    return finErrorKits::EC_SUCCESS;
}
```

2. Add a `finExecSysFuncRegItem` with `_funcName`, `_paramCsvList`, `_funcCall`, `_category`,
   `_prototype` and `_description`, and insert it into the `_finSysFuncXxxList[]` array of the
   matching `finExecFuncXxx.cpp`.
3. Make sure that `.cpp` is listed in `CMakeLists.txt` (`SOURCES`) and in `FigureItNow7.pro`.
4. Re-run the wiki generator `_tools/generate_builtin_functions.py` so
   [Built-in Functions](Builtin-Functions) matches the new metadata.

Registration itself is static: `finExecFunction::registSysFuncAll()` fills `_sysFuncList`, and
`installSystemFunctions()` puts the entries into the root environment when it is first created.

### Add an operator

Touch both ends of the pipeline:

1. `finLexNode::Operator` — add the enum value.
2. `finLexReader` — recognise the token.
3. `finSyntaxReader` — give it a precedence position and the right before/after operand count.
4. `finExecOperartorCalc` — implement the evaluation and its type rules.
5. Update [Language: Expressions and Operators](Language-Expressions-and-Operators), including the
   precedence table.

### Add a figure primitive

Subclass `finFigureObject`, add a member to `finFigureObject::Type`, implement `is3DFigure()` and
`getPixelFigurePath()`, and create the object from a system function in `finExecFuncFiguring.cpp`.
The panel layer needs no change because it only consumes `finFigurePath`.

### Add a configuration key

Add the getter/setter to `finFigureConfig` or `finGraphConfig`, then add the matching branch to
**both** `_sysfunc_read_*_config` and `_sysfunc_write_*_config` in `finExecFuncFiguring.cpp`, and
document the key in [Figure and Graph Configuration](Configuration-Files). If the key should be
editable in the GUI, add it to the corresponding dialog as well.

### Add a statement or keyword

Add the keyword to the lexer's keyword recognition, a `finSyntaxNode::Type` (or a new node shape) to
the parser, and an `instantExecute()` branch to `finExecMachine`. Then extend
[Script Language](Script-Language) and the matching sub-page.

## Conventions

* **Mutators throw.** New code follows the current direction: mutating methods return `void` and
  throw via `finThrow` / `finThrowFatal`, while query-style APIs still return `finErrorCode`
  (`EC_SUCCESS`, warnings, failures) with the helpers in `finErrorKits`.
* **Two type hierarchies.** `finLexNode::Type` / `::Operator` describe source tokens;
  `finExecVariable::Type` describes runtime values. Do not mix them.
* **Precedence lives in the parser.** The AST does not encode precedence.
* **120 columns.** Code, comments, Doxygen blocks and preprocessor lines all stop at 120 columns.
* **License header.** Every source file starts with the GPL-3 header and `Author: Yulong Yu`; use the
  current year on new files.
* **`finExecOperartorCalc` is misspelled.** Keep the name; it is referenced exactly like that in
  `CMakeLists.txt` and `FigureItNow7.pro`.
* **C++17 and Qt 6** (`Core Widgets Svg PrintSupport`), no other dependencies. On Windows only
  MinGW-w64 is supported; `CMakeLists.txt` rejects MSVC/clang-cl at configure time.
* **`compile_commands.json`** in the build directory is the IntelliSense source of truth.

## Build and release

* `CMakePresets.json` fixes the generator and build directory; `cmake/FindBuildEnv.cmake` locates Qt
  (and, on Windows, that Qt's companion MinGW) from `QTDIR`, `MINGW_PATH` and the platform install
  roots, unless `CMAKE_PREFIX_PATH` / `Qt6_DIR` / the compiler is given explicitly.
* `cmake/BuildVersion.cmake` is the single implementation of the version rule
  (`git describe --tags --dirty --always` → `0.5.173`); `PROJECT_VERSION`, the compiled-in macros,
  the About dialog and `packaging/build_installer.ps1` all consume it.
* `cmake/VscodeConfig.cmake` writes `.vscode/settings.json` and `launch.json` at configure time
  (`-DFIN_GENERATE_VSCODE_CONFIG=OFF` skips it). Both files are generated and git-ignored.
* Pushing a tag runs `.github/workflows/release-installer.yml`, which builds the Windows installer
  and attaches it to the GitHub release.
* The same tag push runs `.github/workflows/sync-wiki.yml`, which regenerates `Builtin-Functions`
  and `Builtin-Constants` from the tagged sources, validates the wiki and pushes the result. It
  needs a `WIKI_SYNC_TOKEN` secret with write access to `<owner>/<repo>.wiki` and skips with a
  notice when the secret is absent. It triggers on the tag, not on `release`, because a release
  created with `GITHUB_TOKEN` does not start new workflow runs.

## Where to look next

| Topic | File(s) |
| --- | --- |
| Token and operator lists | `finLexNode.h` |
| Statement shapes and syntax errors | `finSyntaxReader.cpp`, `finSyntaxNode.h` |
| Execution dispatch | `finExecMachine.cpp` |
| Variable/array/colour representation | `finExecVariable.cpp` |
| Operator semantics | `finExecOperartorCalc.cpp` |
| Primitive geometry | `finFigureObject.cpp`, `finFigureAlg.cpp` |
| Script→pixel mapping | `finGraphConfig.cpp`, `finGraphTrans.cpp` |
| GUI wiring | `MainWindow.cpp`, `finUiScriptEditor.cpp` |
| Console wiring | `finUiCommandLine.cpp` |

## See also

* [Script Language](Script-Language) — the language this pipeline implements
* [Built-in Functions](Builtin-Functions) — the registered system function table
* [Figure and Graph Configuration](Configuration-Files) — the two configuration objects
* [Command Line](Command-Line) — the console front end in use
* [FAQ and Troubleshooting](FAQ-and-Troubleshooting) — behaviour of the current implementation
