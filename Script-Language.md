# Script Language

FIN-script is the C-like language that FigureItNow compiles into a figure. You write the figure
as code; the built-in compiler runs it and turns the produced figure objects into the picture you
see on the panel or export.

```c
clear_fig();
axis();

plot_parametric(-6 * PI, 6 * PI, "parm_butterfly");
```

This page is the map of the language: it shows how a program is built from statements, what each
kind of statement looks like, and where to find the details.

## Program structure

A script is a sequence of **statements**, executed from top to bottom (unless a jump changes the
order). Three lexical rules apply everywhere:

* **`;` ends a statement.** A missing `;` at the end of the script is reported as the warning
  `Statement is not terminated by ';'.` and the script still runs; inside the script it is an
  error.
* **`{ ... }` groups statements** into a block, which is what the bodies of branches, loops and
  functions use.
* **Comments** are `// to the end of the line` and `/* ... */`, including multi-line blocks.

Names are case sensitive. Whitespace and line breaks are insignificant except inside a string
literal, where an unescaped line break ends the string.

## The seven kinds of statement

| Kind | Syntax | Purpose |
| --- | --- | --- |
| Expression statement | `expr;` | Compute something, call a function, draw. |
| Variable declaration | `var a;` · `var b = 1;` · `var c = 1, d = "x";` | Introduce variables; they must be declared before use. |
| Function definition | `name (p1, p2) { statements }` | Define a function. There is **no `func` keyword**. |
| Branch | `if (cond) {...} elif (cond2) {...} else {...}` | Choose a path. `elif`, not `else if`. |
| Loop | `for (init; cond; step) {...}` · `while (cond) {...}` | Repeat statements. |
| Label | `name:` | A named position for `goto`. |
| Flow control | `goto name;` · `break;` · `continue;` · `return [expr];` · `exit [expr];` | Leave the normal top-to-bottom order. |

### Expression statements

Anything that produces a value can stand as a statement, which is how a figure gets drawn:

```c
clear_fig();
write_fig_config("fill_color", named_color("lightGray"));
circle(0, 0, 2);
```

Operators and literals are covered in [Language: Expressions and
Operators](Language-Expressions-and-Operators), the callable functions in [Built-in
Functions](Builtin-Functions).

### Variable declarations

```c
var a;                          // NIL until assigned
var b = 0;
var c = 3.14, d = "hello", e = (c + 1) * 2;
```

`var` declares a name in the current function's environment; declaring the same name twice in one
scope is an error (`Variable has already existed.`). Values keep the type they were given, so a
variable that holds a number cannot later be assigned a string — declare a new variable instead.

### Function definitions

```c
factorial(n)
{
    if ( n <= 1 ) { return 1; }
    return n * factorial(n - 1);
}
```

A definition is a name, a parameter list and a statement block. Definitions are registered while the
script runs, top to bottom, so a function must appear **before** the statement that first calls it;
calling a function that has not been defined yet fails with `Function name not found.` Recursion is
fine, because by the time the recursive call happens the definition has already run.
Invocation uses the same form as a built-in: `factorial(10)`.

### Branches

```c
if ( h < 2 ) {
    write_fig_config("fill_color", named_color("lightGreen"));
} elif ( h < 4 ) {
    write_fig_config("fill_color", named_color("yellow"));
} else {
    write_fig_config("fill_color", named_color("red"));
}
```

The condition is any expression; it is converted to a logic value with the rules listed in
[Language: Expressions and Operators](Language-Expressions-and-Operators#logic-and-truthiness).
`else if` is not valid syntax — write `elif`.

### Loops

```c
var i;
for ( i = 0; i < 10; i++ ) {
    rect(-7 + i * 1.5, -2, 1.2, 1);
}

var x = -8;
while ( x <= 8 ) {
    x = x + 0.25;
    if ( x < -5 ) { continue; }
    if ( x > 5 ) { break; }
    draw_dot(x, sin(x) * 2);
}
```

`for` takes three parts separated by `;`: initialisation, condition and step. `while` takes one
condition. `break` leaves the innermost loop, `continue` jumps to its next iteration.

### Labels and jumps

```c
var n = 0;
again:
n = n + 1;
if ( n < 3 ) { goto again; }
```

`goto` may target a label defined in the enclosing statement list — the same block or an outer one;
a label declared inside a nested block is not reachable from outside it. `return` ends the current
function (with an optional value) and `exit` ends the whole script.

## Where to go next

| Topic | Page |
| --- | --- |
| Literals, all 32 operators, precedence, truthiness | [Language: Expressions and Operators](Language-Expressions-and-Operators) |
| Every built-in function, by category | [Built-in Functions](Builtin-Functions) |
| `PI`, `E`, `NIL`, unit prefixes, 41 named constants | [Built-in Constants](Builtin-Constants) |
| Build the program, draw the first figure, export it | [Getting Started](Getting-Started) |
| Variables, the runtime types, scope and conversion | [Language: Variables and Types](Language-Variables-and-Types) |
| Branches, loops, labels and jumps in depth | [Language: Control Flow](Language-Control-Flow) |
| Functions, parameters and extra arguments | [Language: Functions](Language-Functions) |
| Arrays, vectors and matrices | [Language: Arrays and Matrices](Language-Arrays-and-Matrices) |
| The window, the dialogs and the export commands | [GUI Guide](GUI-Guide) |
| Headless rendering and its switches | [Command Line](Command-Line) |
| Panel, colours, fonts and arrowheads in depth | [Figure and Graph Configuration](Configuration-Files) |
| A runnable script for a concrete drawing task | [Examples Cookbook](Examples-Cookbook) |
| Diagnose an error or an empty figure | [FAQ and Troubleshooting](FAQ-and-Troubleshooting) |

## If you already know C

FIN-script looks like C but differs in ways that matter:

| Topic | FIN-script | C |
| --- | --- | --- |
| Not equal | `<>` or `!=` | `!=` |
| Power | `^` (left-associative) | `pow()`, no operator |
| Bitwise XOR | `$` (logic XOR is `$$`) | `^` |
| Logical NOT | `~~`, or `!` in prefix position | `!` |
| Factorial | `!` in postfix position (`5!`) | none |
| Logical operators | no short circuit; both sides always evaluate | short circuit |
| Unary minus vs power | `-2 ^ 2` is `(-2) ^ 2` = `4` | no power operator (`^` is XOR) |
| Function definition | `name (args) { ... }` | `type name (args) { ... }` |
| Else-if | `elif` | `else if` |
| Declaration keyword | `var`, one type-less form | typed declarations |
| Assignment | type must already match (or be `NIL`); no `+=` | implicit conversion, compound assignment |
| Arrays | grow automatically; numeric index only; no slicing | fixed size, pointers |
| Extra arguments | allowed; read with `ext_arg(idx)` | not possible |
| Parameter passing | by reference (a parameter links to the caller's variable) | by value |

## See also

* [Getting Started](Getting-Started)
* [Language: Expressions and Operators](Language-Expressions-and-Operators)
* [Built-in Functions](Builtin-Functions)
* [Built-in Constants](Builtin-Constants)
* [Examples Cookbook](Examples-Cookbook)
