# FigureItNow Wiki

![FigureItNow](https://raw.githubusercontent.com/yuylong/FigureItNow/master/FigureItNow7/icons/main-thumb.png)

FigureItNow (FIN) draws mathematical figures from a short script instead of a mouse-driven editor.
You describe the figure in a C-like language and the built-in compiler turns the code into a
rendered picture that can be exported as PDF, SVG or a raster image.

```c
clear_fig();
axis();

plot_parametric(-6 * PI, 6 * PI, "parm_butterfly");
```

## Start here

| I want to... | Go to |
| --- | --- |
| Install the application and draw the first figure | [Getting Started](Getting-Started) |
| Download the Windows installer | [Latest release](https://github.com/yuylong/FigureItNow/releases/latest) |
| Build the application from source | [Getting Started § Build from source](Getting-Started#option-b-build-from-source) |
| Learn the window, its menus and dialogs | [GUI Guide](GUI-Guide) |
| Render scripts without opening a window | [Command Line](Command-Line) |
| Learn the script language | [Script Language](Script-Language) |
| Look up an operator or its precedence | [Language: Expressions and Operators](Language-Expressions-and-Operators) |
| Look up a declared type, scope or truthiness rule | [Language: Variables and Types](Language-Variables-and-Types) |
| Look up a built-in function | [Built-in Functions](Builtin-Functions) |
| Look up `PI`, `E` or another constant | [Built-in Constants](Builtin-Constants) |
| Copy a recipe for a task (curves, data, matrices, 3D) | [Examples Cookbook](Examples-Cookbook) |
| Change the panel size, colours, fonts or arrowheads | [Figure and Graph Configuration](Configuration-Files) |
| Fix an error or an empty figure | [FAQ and Troubleshooting](FAQ-and-Troubleshooting) |
| Find a runnable sample script | `examples/` in the [repository](https://github.com/yuylong/FigureItNow/tree/master/examples) |

## What FIN-script gives you

* A C-like language: variables, user-defined functions, expressions, branches, loops, arrays and
  matrices.
* 114 built-in functions for mathematics, strings, plotting (explicit, parametric, polar, implicit
  equations, point sets), figure styling and image/CSV handling.
* 57 built-in constants, including `PI`, `E`, unit prefixes and 41 named mathematical constants.
* A GUI with a script editor, syntax highlighting, a built-in function browser and a live figure
  panel, plus a headless mode for batch rendering.
* Export to PDF, SVG, PNG, JPEG, BMP, PPM, TIFF, XBM and XPM.

## Wiki index

| Page | Contents |
| --- | --- |
| [Getting Started](Getting-Started) | Install or build, draw the first figure, tour the window, export, console mode. |
| [GUI Guide](GUI-Guide) | Every menu, shortcut, dock and dialog of the main window, plus export and language settings. |
| [Command Line](Command-Line) | Batch rendering: `-c`, input files, output types, file naming, streams and recipes. |
| [Script Language](Script-Language) | Program structure, the seven kinds of statement, differences from C. |
| [Language: Expressions and Operators](Language-Expressions-and-Operators) | Literals, the complete 32-operator table with precedence, truthiness, assignment rules. |
| [Language: Variables and Types](Language-Variables-and-Types) | `var` declarations, the five runtime types, scope, conversion and truthiness. |
| [Language: Control Flow](Language-Control-Flow) | `if`/`elif`/`else`, `while`, `for`, labels and `goto`, `break`/`continue`/`return`/`exit`. |
| [Language: Functions](Language-Functions) | Definitions, call order, reference parameters, extra arguments, return values, call stack. |
| [Language: Arrays and Matrices](Language-Arrays-and-Matrices) | Building and indexing arrays, matrix shapes, copies versus references, the array/matrix functions. |
| [Built-in Functions](Builtin-Functions) | Every built-in function with prototype and description, generated from the sources. |
| [Built-in Constants](Builtin-Constants) | Every system variable and its value, generated from the sources. |
| [Figure and Graph Configuration](Configuration-Files) | Every figure and panel key, its default and value format, transforms, known limitations. |
| [Examples Cookbook](Examples-Cookbook) | Task-oriented, runnable recipes and a tour of the ten shipped examples. |
| [FAQ and Troubleshooting](FAQ-and-Troubleshooting) | Empty panels, every common message, export and console quirks, crash triggers. |
| [Architecture](Architecture) | The lexer → parser → machine → figure → renderer pipeline and the extension points. |
| [FigureItNow Script Language](FigureItNow-Script-Language) | Legacy entry point kept for existing links. |

## Project links

* [Source repository](https://github.com/yuylong/FigureItNow)
* [Issue tracker](https://github.com/yuylong/FigureItNow/issues)
* [Releases](https://github.com/yuylong/FigureItNow/releases)

## License

FigureItNow is distributed under the GNU General Public License, version 3. See
[LICENSE](https://github.com/yuylong/FigureItNow/blob/master/LICENSE) for details.