# Language: Control-Flow

A script runs its statements from top to bottom. Branches, loops and jumps are what change that
order. All of them take their conditions from [the truthiness rules](Language-Variables-and-Types#truthiness),
and all of their bodies are **brace-delimited blocks** — there is no single-statement form.

```c
var i;
for (i = 0; i < 4; i++) {          // braces are mandatory
    if (i % 2 == 0) { draw_dot(i, 0); }
}
```

`if (1) draw_dot(0, 0);` and `while (1) i++;` are both rejected with `Unrecognized symbol.`

## Blocks and scope

`{ ... }` groups statements and opens a scope: variables declared inside exist only until the
closing brace, and each time a loop body runs it gets a fresh set of them. Name lookup and shadowing
are described in [Language: Variables and Types](Language-Variables-and-Types#scope).

```c
var a = 1;
{
    var b = 2;
    a = a + b;          // the block can read and write the outer a
}
print(a);               // 3
print(b);               // runtime error: Cannot find variable.
```

> **Known limitation.** A bare block that is the *first* statement of a script breaks the statement
> that follows it: the script stops with `Invalid expression.` Start the script with any other
> statement (a call such as `clear_fig();` is enough) if you need a leading block.

## Branches: `if` / `elif` / `else`

```c
if ( h < 2 ) {
    write_fig_config("fill_color", named_color("lightGreen"));
} elif ( h < 4 ) {
    write_fig_config("fill_color", named_color("yellow"));
} else {
    write_fig_config("fill_color", named_color("red"));
}
```

* The chain is tested from the top; the first true condition wins and the remaining conditions are
  not evaluated.
* `elif` is a keyword. `else if` is a syntax error — there is no way to nest an `if` after `else`
  without braces.
* `else` is optional and may appear only once, at the end.
* A chain with no `else` simply does nothing when every condition is false.

```c
var x = 9;
var r = "none";
if (x < 3) { r = "A"; } elif (x < 6) { r = "B"; }
print(r);              // none
```

## Loops

### `while`

```c
var x = -8;
while ( x <= 8 ) {
    x = x + 0.25;
    if ( x < -5 ) { continue; }
    if ( x > 5 ) { break; }
    draw_dot(x, sin(x) * 2);
}
```

The condition is evaluated before every iteration; a false condition ends the loop. `while` has no
`else` clause and no loop variable of its own.

### `for`

```c
var i;
for ( i = 0; i < 10; i++ ) {
    rect(-7 + i * 1.5, -2, 1.2, 1);
}
```

`for` takes three sections separated by `;`:

| Section | Runs | May be empty |
| --- | --- | --- |
| Initialisation | Once, before the first condition test | Yes: `for (; i < 3; i++)` |
| Condition | Before every iteration; empty means "always true" | Yes: `for (i = 0; ; i++)` |
| Step | After every iteration, including after `continue` | No |

Omitting the step section, or writing `for (;;)`, is a compile error:

```
for head must contain exactly three sub-nodes.
```

`break` leaves the loop *before* the step runs; `continue` jumps to the step, so a `for (i = 0; i < n; i++)`
always advances. The initialisation is not a scope of its own — a variable declared there stays visible
after the loop:

```c
for (var i = 0; i < 3; i++) { }
print(i);              // 3
```

A loop body can nest other loops; `break` and `continue` always belong to the innermost enclosing
loop:

```c
var i, j, r = "";
for (i = 0; i < 2; i++) {
    for (j = 0; j < 3; j++) {
        if (j == 1) { break; }      // leaves the inner loop only
        r = r + i + "" + j + ";";
    }
}
print(r);              // 00;10;
```

## Jumps

| Statement | Effect |
| --- | --- |
| `break;` | Leave the innermost enclosing loop. |
| `continue;` | Skip to the next iteration of the innermost enclosing loop (running the `for` step). |
| `return;` / `return expr;` | Leave the current function, optionally with a value. |
| `exit;` / `exit(expr);` | End the whole script, wherever it is. |
| `goto label;` | Continue at the statement whose label is `label`. |

`break;` and `continue;` outside a loop are not rejected by the parser; the script simply stops
executing without drawing anything, so keep them inside loop bodies.

### Labels and `goto`

A label is a name followed by `:` and stands in front of a statement (or on its own line):

```c
var n = 0;
again:
n = n + 1;
if ( n < 3 ) { goto again; }
print(n);              // 3
```

The reachable labels of a `goto` are the ones declared in the statement list that contains it and in
the enclosing statement lists — the same block, or an outer block up to the top level of the
function. That gives three practical rules:

* **Jumping out** of a nested block to a label further down in the outer list works.
* **Jumping in** to a label inside a nested block (or inside a loop body) does not: the script fails
  to run and nothing is drawn.
* **Jumping across a function boundary** does not work either. Labels are local to the function they
  appear in; a `goto` from inside a function cannot reach a top-level label, and that case reports
  `Encounter unhandlable flow control.`

A `goto` to a label that does not exist also stops the script without producing a figure. In other
words, `goto` is resolved while the script runs, not while it is parsed.

## Leaving a script

`return` at the top level of a script (outside any function) ends the script immediately, which is a
quiet way to stop early when the rest of the script depends on something that is not available:

```c
print("before");
return;
print("after");        // never runs
```

`exit` does the same from anywhere, including inside nested calls. Its optional value is evaluated
and discarded; the run is recorded as `INFO: Exit requested with a value.` in the diagnostic list:

```c
print("before");
exit(5);
print("after");        // never runs
```

## Errors you can hit

| Message | Cause |
| --- | --- |
| `Unrecognized symbol.` | A statement that does not start with a known keyword, a call or an expression — for example a body written without braces. |
| `Operator has no non-before-param form.` | A reserved word used as an operand, such as `else if`. |
| `for head must contain exactly three sub-nodes.` | A `for` header with a missing step section or an entirely empty header. |
| `Unrecognized loop head.` / `Unrecognized loop body.` | A malformed `for` header or a loop body that is not a block. |
| `Encounter unhandlable flow control.` | `goto` leaving a function, or another jump that no enclosing statement list accepts. |
| `Flower bracket contains an invalid syntax node type.` | A function definition inside a block or inside another function (see [Language: Functions](Language-Functions)). |

Branch and loop conditions are evaluated with the same truthiness rules as the logical operators;
remember that a non-empty string such as `"hello"` is **false** and that `&&` / `||` do not
short-circuit.

## See also

* [Script Language](Script-Language) — the statement map
* [Language: Variables and Types](Language-Variables-and-Types) — declarations, scope and truthiness
* [Language: Functions](Language-Functions) — `return`, recursion and call scope
* [Language: Expressions and Operators](Language-Expressions-and-Operators) — conditions and comparisons
