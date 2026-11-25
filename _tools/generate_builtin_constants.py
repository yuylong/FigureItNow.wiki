#!/usr/bin/env python3
"""Generate the wiki page `Builtin-Constants.md` from `finExecVariableSysvar.cpp`.

Every system variable is created by `_sysvar_gen_num_var(name, value)` or
`_sysvar_gen_str_var(name, value)` in the application source. This script extracts those
definitions, evaluates the numeric expressions, and writes one table per group so the values
recorded in the wiki cannot drift away from the values compiled into the application.

Usage (from the wiki repository root):

    python _tools/generate_builtin_constants.py [path/to/FigureItNow7] [output.md]
"""

import io
import math
import os
import re
import sys

NUM_RE = re.compile(r'_sysvar_gen_num_var\(QString\("([A-Z0-9_]+)"\),\s*([^;]+?)\);')
STR_RE = re.compile(r'_sysvar_gen_str_var\(QString\("([A-Z0-9_]+)"\),\s*(.+?)\);')

# Short gloss for each variable. The value column is generated; this map only explains the name.
DESCRIPTIONS = {
    "NIL": "The null value. A variable declared without an initializer starts as `NIL`.",
    "PI": "π, the ratio of a circle's circumference to its diameter.",
    "E": "e, Euler's number, the base of the natural logarithm.",
    "KILO": "Unit prefix, 10³.",
    "MILLION": "Unit prefix, 10⁶.",
    "BILLION": "Unit prefix, 10⁹.",
    "TRILLION": "Unit prefix, 10¹².",
    "QUARTER": "1/4.",
    "PERCENT": "1/100.",
    "PERMILLE": "1/1000.",
    "PPM": "Parts per million, 10⁻⁶.",
    "PPB": "Parts per billion, 10⁻⁹.",
    "PYTHAGORAS_CONST": "Pythagoras' constant, √2.",
    "THEODORUS_CONST": "Theodorus' constant, √3.",
    "EULER_MASCHERONI_CONST": "Euler–Mascheroni constant γ.",
    "GOLDEN_RATIO": "Golden ratio φ.",
    "MEISSEL_MERTENS_CONST": "Meissel–Mertens constant.",
    "BERNSTEINS_CONST": "Bernstein's constant.",
    "GAUSS_KUZMIN_WIRSING_CONST": "Gauss–Kuzmin–Wirsing constant.",
    "HAFNER_SARNAK_MCCURLEY_CONST": "Hafner–Sarnak–McCurley constant.",
    "LANDAUS_CONST": "Landau's constant.",
    "OMEGA_CONST": "Omega constant, the solution of x·eˣ = 1.",
    "GOLOMB_DICKMAN_CONST": "Golomb–Dickman constant.",
    "CAHENS_CONST": "Cahen's constant.",
    "TWIN_PRIME_CONST": "Twin prime constant.",
    "LAPLACE_LIMIT": "Laplace limit.",
    "EMBREE_TREFETHEN_CONST": "Embree–Trefethen constant.",
    "LANDAU_RAMANUJAN_CONST": "Landau–Ramanujan constant.",
    "ALLADI_GRINSTEAD_CONST": "Alladi–Grinstead constant.",
    "PRIME_QUAD_BRUNS_CONST": "Brun's constant for prime quadruplets.",
    "CATALANS_CONST": "Catalan's constant.",
    "LEGENDRES_CONST": "Legendre's constant.",
    "LENGYELS_CONST": "Lengyel's constant.",
    "VISWANATHS_CONST": "Viswanath's constant.",
    "APERYS_CONST": "Apéry's constant, ζ(3).",
    "CONWAYS_CONST": "Conway's constant.",
    "MILLS_CONST": "Mills' constant.",
    "PLASTIC_CONST": "Plastic number, the real root of x³ = x + 1.",
    "RAMANUJAN_SOLDNER_CONST": "Ramanujan–Soldner constant.",
    "BACKHOUSES_CONST": "Backhouse's constant.",
    "PORTERS_CONST": "Porter's constant.",
    "LIEBS_SQR_ICE_CONST": "Lieb's square ice constant.",
    "ERDOS_BORWEIN_CONST": "Erdős–Borwein constant.",
    "NIVENS_CONST": "Niven's constant.",
    "TWIN_PRIMES_BRUNS_CONST": "Brun's constant for twin primes.",
    "UNIVERSAL_PARABOLIC_CONST": "Universal parabolic constant.",
    "FEIGENBAUM_CONST_2ND": "Second Feigenbaum constant δ.",
    "SIERPINSKIS_CONST": "Sierpiński's constant.",
    "KHINCHINS_CONST": "Khinchin's constant.",
    "FRANSEN_ROBINSON_CONST": "Fransén–Robinson constant.",
    "LEVYS_CONST": "Lévy's constant.",
    "RECIPROCAL_FIBONACCI_CONST": "Reciprocal Fibonacci constant.",
    "FEIGENBAUM_CONST": "First Feigenbaum constant α.",
    "APP_NAME": "Application name.",
    "APP_PRIME_VER": "Application major (prime) version.",
    "APP_VERSION": "Full application version, derived from `git describe` at build time.",
    "APP_AUTHOR": "Application author.",
}

UNIT_PREFIXES = ["KILO", "MILLION", "BILLION", "TRILLION",
                 "QUARTER", "PERCENT", "PERMILLE", "PPM", "PPB"]


def evaluate(expr):
    """Evaluate the numeric C++ expression used in the source, or return None."""
    text = expr.strip()
    text = text.replace("M_PI", repr(math.pi)).replace("M_E", repr(math.e))
    text = re.sub(r'\bsqrt\s*\(', 'math.sqrt(', text)
    text = re.sub(r'\bpow\s*\(', 'math.pow(', text)
    text = re.sub(r'\bfabs\s*\(', 'math.fabs(', text)
    if not re.fullmatch(r'[0-9eE+\-*/()., a-z]*', text):
        return None
    try:
        return float(eval(text))
    except Exception:
        return None


def format_value(value, expr):
    if value is None:
        return "—"
    if float(value).is_integer() and abs(value) < 1e16:
        return "%.0f" % value
    # repr() gives the shortest text that round-trips to the same double.
    return repr(float(value))


def collect(source_path):
    with io.open(source_path, encoding="utf-8") as handle:
        text = handle.read()

    entries = []
    if re.search(r'setName\(QString\("NIL"\)\)', text):
        entries.append({"name": "NIL", "value": "—", "expr": "NULL", "group": "special"})

    numbers = [(name, expr.strip()) for name, expr in NUM_RE.findall(text)]
    strings = [(name, expr.strip()) for name, expr in STR_RE.findall(text)]

    for name, expr in numbers:
        if name in UNIT_PREFIXES:
            group = "prefix"
        elif name in ("PI", "E"):
            group = "basic"
        else:
            group = "math"
        entries.append({"name": name, "value": format_value(evaluate(expr), expr),
                        "expr": expr, "group": group})

    for name, expr in strings:
        entries.append({"name": name, "value": expr, "expr": expr, "group": "app"})
    return entries


WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
         "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen",
         "Eighteen", "Nineteen", "Twenty"]


def words(count):
    if count <= 20:
        return WORDS[count]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty"]
    if count < 60:
        return tens[count // 10] + ("-" + WORDS[count % 10] if count % 10 else "")
    return str(count)


def render(entries):
    groups = {
        "special": [e for e in entries if e["group"] == "special"],
        "basic": [e for e in entries if e["group"] == "basic"],
        "prefix": [e for e in entries if e["group"] == "prefix"],
        "math": [e for e in entries if e["group"] == "math"],
        "app": [e for e in entries if e["group"] == "app"],
    }
    numeric_total = len(groups["basic"]) + len(groups["prefix"]) + len(groups["math"])

    lines = [
        "# Built-in Constants",
        "",
        "FigureItNow installs a set of system variables into the root environment at start-up. They are "
        "available to every script, in every function, without a `var` declaration, and they are **write "
        "protected**: assigning to one of them is rejected at run time with "
        "`Invalid expression.`.",
        "",
        "This page is generated from `finExecVariableSysvar.cpp`, which is the single source of truth for "
        "the %d numeric constants, `NIL` and the %d application strings below."
        % (numeric_total, len(groups["app"])),
        "",
    ]

    def table(group, header="Constant"):
        out = ["| %s | Value | Description |" % header, "| --- | --- | --- |"]
        for item in group:
            value = item["value"]
            if item["group"] == "app":
                if item["name"] == "APP_VERSION":
                    value = "*(build metadata)*"
                else:
                    value = "`%s`" % value.strip('QString()"')
            out.append("| `%s` | %s | %s |"
                       % (item["name"], value, DESCRIPTIONS.get(item["name"], "")))
        return out

    lines += ["## Basic constants", ""]
    lines += table(groups["basic"])

    lines += ["", "## Unit prefixes", "",
              "Multiplying by these keeps the arithmetic readable:", "",
              "```c",
              "var bandwidth = 4.5 * MILLION;   // 4500000",
              "var duty      = 25 * PERCENT;    // 0.25",
              "```", ""]
    lines += table(groups["prefix"])

    lines += ["", "## Mathematical constants", "",
              "%s named constants, mostly limits and constants from number theory. Values are shown "
              "with the shortest decimal form that round-trips to the same 64-bit `double`."
              % words(len(groups["math"])).capitalize(), ""]
    lines += table(groups["math"])

    lines += ["", "## Special value", ""]
    lines += table(groups["special"])

    lines += ["", "## Application information", "",
              "Useful in a figure caption or in `print()` output:", "",
              "```c",
              'draw_text("Drawn with " + APP_NAME + " " + APP_VERSION, -7, -4, 0, 0.8);',
              "```", ""]
    lines += table(groups["app"], header="Variable")

    lines += [
        "",
        "## See also",
        "",
        "* [Built-in Functions](Builtin-Functions)",
        "* [Script Language](Script-Language)",
        "* [Language: Expressions and Operators](Language-Expressions-and-Operators)",
        "* [Getting Started](Getting-Started)",
        "",
    ]
    return "\n".join(lines)


def main():
    source_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join("..", "FigureItNow", "FigureItNow7")
    output = sys.argv[2] if len(sys.argv) > 2 else "Builtin-Constants.md"

    source_path = os.path.join(source_dir, "finExecVariableSysvar.cpp")
    if not os.path.isfile(source_path):
        sys.exit("Source file not found: %s" % os.path.abspath(source_path))

    entries = collect(source_path)
    with io.open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(entries))
    print("Wrote %s (%d constants)" % (output, len(entries)))


if __name__ == "__main__":
    main()
