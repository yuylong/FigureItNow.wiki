#!/usr/bin/env python3
"""Generate the wiki page `Builtin-Functions.md` from the FIN-7 sources.

The built-in function catalog is declared in `finExecSysFuncRegItem` records inside every
`finExecFunc*.cpp` of the application source. Each record already carries the script-visible
name, the declared parameters, a prototype and a description, so the reference page is derived
from the code instead of being maintained by hand.

Usage (from the wiki repository root):

    python _tools/generate_builtin_functions.py [path/to/FigureItNow7] [output.md]

The first argument defaults to `../FigureItNow/FigureItNow7`, the second to
`Builtin-Functions.md` in the current directory.
"""

import glob
import io
import os
import re
import sys

REGISTRATION_HEAD = re.compile(
    r'static struct finExecSysFuncRegItem (_funcRegItem_\w+)\s*=\s*\{')
CATEGORY_DEF = re.compile(r'static QString _defFuncCtg\("([^"]+)"\)')

# Hand-written introduction per category. The function tables themselves are generated.
CATEGORY_NOTES = {
    "Figuring": (
        "Drawing primitives, colors and the figure/graph configuration accessors. Every call "
        "appends an object to the current figure, so the style written by `write_fig_config()` "
        "at the moment of the call is what that object keeps."
    ),
    "Plotting": (
        "Curve plotting. The plotted function is always named by a **string** and may be either a "
        "built-in function or one defined in the script; the arguments after the function name are "
        "bound to the remaining parameters of that function ([Finite sampling](#sampling-details))."
    ),
    "Matrix": (
        "Array, vector and matrix construction and arithmetic. An array is a one-dimensional list of "
        "values, a matrix is an array of equally sized numeric row arrays, and a vector is a plain "
        "numeric array."
    ),
    "String Operations": (
        "String inspection and conversion. `chr_*` reads the code of the first character, `*_chr` "
        "builds a one-character string from a code."
    ),
    "Mathematics": (
        "Scalar mathematics plus the named curve and implicit-equation formulas used by the plotting "
        "functions. Angles are always in radians."
    ),
    "System": (
        "Reflection helpers (extra arguments, call stack), dynamic invocation and console output. "
        "`print*()` writes to the process output, which makes it most useful in console mode."
    ),
    "File Operations": (
        "Image and CSV input/output. A relative path is resolved against the directory of the running "
        "script, not against the current working directory."
    ),
}

CATEGORY_ORDER = [
    "Figuring", "Plotting", "Matrix", "String Operations",
    "Mathematics", "System", "File Operations",
]

FIELD_RE = r'(?:/\*\.{0}\s*=\*/|\.{0}\s*=)\s*((?:QString\s*\(\s*)?"(?:[^"\\]|\\.)*"' \
           r'(?:\s*"(?:[^"\\]|\\.)*")*\s*\)?)'


def read_utf8(path):
    with io.open(path, encoding="utf-8") as handle:
        return handle.read()


def extract_block(text, open_index):
    """Return the registration block that starts at the `{` at *open_index*."""
    depth = 0
    for index in range(open_index, len(text)):
        char = text[index]
        if char == '{':
            depth += 1
        elif char == '}':
            depth -= 1
            if depth == 0:
                return text[open_index:index + 1]
    raise ValueError("Unterminated registration block")


def unquote(raw):
    """Turn a C++ QString literal (possibly split over several lines) into plain text."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', raw)
    value = "".join(parts)
    return value.replace('\\"', '"').replace("\\'", "'").replace('\\\\', '\\')


def field(block, name):
    match = re.search(FIELD_RE.format(name), block, re.S)
    return unquote(match.group(1)) if match else ""


def collect(source_dir):
    items = []
    for path in sorted(glob.glob(os.path.join(source_dir, "finExecFunc*.cpp"))):
        text = read_utf8(path)
        category_match = CATEGORY_DEF.search(text)
        category = category_match.group(1) if category_match else "Other"
        for match in REGISTRATION_HEAD.finditer(text):
            block = extract_block(text, match.end() - 1)
            items.append({
                "source": os.path.basename(path),
                "category": category,
                "name": field(block, "_funcName"),
                "params": field(block, "_paramCsvList"),
                "prototype": field(block, "_prototype"),
                "description": " ".join(field(block, "_description").split()),
            })
    return items


def sort_key(item):
    if item["category"] in CATEGORY_ORDER:
        return (CATEGORY_ORDER.index(item["category"]),)
    return (len(CATEGORY_ORDER),)


def render(items, version_note):
    by_category = {}
    for item in items:
        by_category.setdefault(item["category"], []).append(item)

    categories = sorted(by_category, key=lambda name:
                        CATEGORY_ORDER.index(name) if name in CATEGORY_ORDER
                        else len(CATEGORY_ORDER))

    total = len(items)
    lines = [
        "# Built-in Functions",
        "",
        "FIN-script ships **%d** built-in functions, grouped into %d categories. This page is generated "
        "from the `finExecSysFuncRegItem` metadata in the `finExecFunc*.cpp` sources, so the prototype and "
        "the description always match the code that runs.%s" % (total, len(categories), version_note),
        "",
        "## How to read a prototype",
        "",
        "| Notation | Meaning |",
        "| --- | --- |",
        "| `name (a, b)` | `a` and `b` are the declared parameters, in order. |",
        "| `name (a[, b])` or `name (a[, b, c])` | The bracketed parameters are optional. |",
        "| `name (...)` | The function accepts any number of extra arguments (`print`, for example). |",
        "| `name (a, ...)` | `a` is named, everything after it is passed through (plotting, `run_function`). |",
        "",
        "Two rules apply to every function:",
        "",
        "* **Extra arguments are allowed.** A call may pass more values than the prototype declares; inside a "
        "function body they are reachable with `ext_arg(idx)` and `ext_arg_count()`. Built-ins use them "
        "directly (for example `array(n, ...)` copies the extra values into the new array).",
        "* **Arguments are bound by reference.** A parameter is a link to the caller's variable, so assigning "
        "to a parameter changes the caller's variable as well.",
        "",
        "## Categories",
        "",
        "| Category | Functions | Source file |",
        "| --- | ---: | --- |",
    ]

    for category in categories:
        source = by_category[category][0]["source"]
        lines.append("| [%s](#%s) | %d | `%s` |"
                     % (category, category.lower().replace(" ", "-"), len(by_category[category]), source))

    for category in categories:
        entries = by_category[category]
        lines += ["", "## " + category, ""]
        note = CATEGORY_NOTES.get(category)
        if note:
            lines += [note, ""]
        lines += ["| Function | Prototype | Description |", "| --- | --- | --- |"]
        for item in entries:
            lines.append("| `%s` | `%s` | %s |"
                         % (item["name"], item["prototype"], item["description"].replace("|", "\\|")))

    lines += [
        "",
        "## Sampling details",
        "",
        "`plot_function`, `plot_polar`, `plot_parametric` and `plot_equation` sample the function named by "
        "their string argument over the interval given by the numeric arguments. A sampling point that "
        "produces an invalid value (for example `0 / 0`) is skipped; `plot_stream` splits the line there "
        "instead of drawing across the gap.",
        "",
        "## See also",
        "",
        "* [Built-in Constants](Builtin-Constants)",
        "* [Script Language](Script-Language)",
        "* [Language: Expressions and Operators](Language-Expressions-and-Operators)",
        "* [Getting Started](Getting-Started)",
        "",
    ]
    return "\n".join(lines)


def main():
    source_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join("..", "FigureItNow", "FigureItNow7")
    output = sys.argv[2] if len(sys.argv) > 2 else "Builtin-Functions.md"

    if not os.path.isdir(source_dir):
        sys.exit("Source directory not found: %s" % os.path.abspath(source_dir))

    items = collect(source_dir)
    if not items:
        sys.exit("No finExecSysFuncRegItem records found in %s" % os.path.abspath(source_dir))

    with io.open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(items, ""))
    print("Wrote %s (%d functions)" % (output, len(items)))


if __name__ == "__main__":
    main()
