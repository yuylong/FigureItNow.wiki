# Language: Variables and Types

FIN-script is dynamically typed: there are no type names in the source, and `var` is the only
declaration keyword. A variable starts as `NIL` and takes the type of the first value assigned to
it; from then on it keeps that type, so `1` and `"one"` cannot share a variable. Every value that
flows through a script is one of five kinds described in [The runtime types](#the-runtime-types).

## Declaring variables

```c
var a;                          // NIL until something is assigned
var b = 0;
var c = 3.14, d = "hello", e = (c + 1) * 2;
```

| Form | Meaning |
| --- | --- |
| `var name;` | Declare `name` as `NIL`. |
| `var name = expr;` | Declare `name` with the value of `expr`. |
| `var n1 = e1, n2, n3 = e3;` | A comma-separated list; entries may be bare or initialised. |

Declaring the same name twice in the same scope is an error (`Variable has already existed.`). The
comma form counts as one statement, so `var i = 0, n = 10;` is the usual loop prelude.

Declaration is a **statement**, not an expression: it cannot appear on the right side of `=`, as a
function argument, or inside a `for` head after the first clause. It *is* accepted as the first
clause of `for`, where it behaves as an ordinary declaration in the surrounding scope:

```c
for (var i = 0; i < 3; i++) { draw_dot(i, 0); }
draw_dot(i, -1);                 // i is still visible here, and equals 3
```

## Scope

Every pair of braces `{ ... }` opens a new scope, and so does every function call. Name lookup
starts in the current scope and walks outwards; a declaration in an inner scope **shadows** an outer
one instead of replacing it.

```c
var a = 1;
{
    var a = 2;
    print("inner", a);           // inner 2
}
print("outer", a);               // outer 1
```

| Where the variable is declared | Visible from |
| --- | --- |
| Script top level | Every later statement of the script, including function bodies that run afterwards. |
| A block `{ ... }` (branch body, loop body, bare block) | Only inside that block. |
| A function body | Only inside that function call. Every call gets a fresh set of locals. |

```c
if (1) { var x = 5; print(x); }  // 5
print(x);                        // runtime error: Cannot find variable.

f() { var q = 1; return q; }
f();                             // 1
print(q);                        // runtime error: Cannot find variable.
```

Function bodies can read and assign variables of enclosing scopes; there are no closures, so a
function sees whatever the outer names hold at call time:

```c
var total = 0;
add(n) { total = total + n; }    // reads and writes the outer `total`

add(2);
add(3);
print(total);                    // 5
```

## The runtime types

| Type | Created by | Example | Notes |
| --- | --- | --- | --- |
| `NIL` | `var a;`, a failed read, `return;` | — | The "no value" state. Most operators and built-ins reject it. |
| number | Numeric literals, arithmetic, most math functions | `2.5`, `-7`, `1e-3` | A double. Integers are numbers with no fractional part. |
| string | String literals, `str_*` functions, `"x" + n` | `"hello"`, `""` | Character-based, UTF-8 source text. |
| image | `load_image`, image-returning built-ins | `load_image("a.png")` | A pixel map. Not usable in arithmetic. |
| array | `array`, `vector`, `matrix`, the CSV loaders, the plotting helpers | `array(3, 1, 2, 3)` | One-dimensional list of values; nesting gives vectors, matrices and higher-rank tables. |

A **matrix** is not a separate type: it is an array whose items are all numeric arrays of the same
length. `matrix(row, col, ...)` builds one, and the plotting functions accept that shape wherever
they document "a matrix with two columns". Details are on [Language: Arrays and
Matrices](Language-Arrays-and-Matrices).

The `LINK` type visible in the C++ sources is internal: it is how a function parameter refers back
to the caller's variable, and no script can create or observe one directly.

## Assignment rules

`=` is an operator, so it also produces a value, but three restrictions apply:

1. **The target must be writable.** A variable, or an element of an array variable, is writable.
   A literal (`5 = 1`), a named constant (`PI = 3`) and the result of a call (`sin(0) = 1`) are not,
   because they are write-protected or not left values.
2. **The type must match.** The target may be `NIL` (it adopts the type of the right side) or
   already hold a value of the same type. Assigning a string to a numeric variable fails with
   `Invalid expression.`
3. **The value is copied.** Numbers, strings and images are copied, and an array is deep-copied, so
   the two variables never share storage afterwards.

```c
var a;          // NIL
a = 1;          // ok, a is now a number
a = "x";        // runtime error: Invalid expression.
a = NIL;        // runtime error: Invalid expression.

var s = "x";
s = 5;          // runtime error: Invalid expression.
```

Because a declaration only has to be unique *in its scope*, the same name can hide a built-in
constant or an outer variable:

```c
var PI = 3;     // legal: a local number that shadows the constant
print(PI);      // 3
```

Variable and function names live in separate namespaces, so a variable never prevents calling a
function of the same name, and a user function can shadow a built-in one:

```c
var sin = 7;
print(sin, sin(0));    // 7 0   the variable and the built-in function coexist
```

Names are case sensitive (`Foo` and `foo` differ), must start with a letter or `_`, and cannot be a
reserved word: `var if = 1;` is a compile error. The reserved words are `if`, `elif`, `else`, `for`,
`while`, `continue`, `break`, `return`, `exit`, `goto` and `var`.

## Type checking and conversion

There is no implicit conversion except in one direction of `+`, and no cast syntax. The table below
is the complete set of rules for the operators that care about types; the operator pages linked at
the bottom give precedence and associativity.

| Expression | Allowed operand types | Result |
| --- | --- | --- |
| `a + b` | number + number | number |
| `a + b` | string + string | concatenated string |
| `a + b` | string + number | string (`"x" + 1` → `"x1"`) |
| `a + b` | number + string | runtime error |
| `- * / % ^ !` | number | number |
| `&`, `\|`, `$`, `~` (bitwise) | number (32-bit range) | number |
| `< > <= >=` | number | `0` or `1` |
| `== <> !=` | any two values | `0` or `1`, compared by value (arrays element by element) |
| `&& \|\| ~~ $$` | any value, via truthiness | `0` or `1` |
| `a[i]` | array (or `NIL`) + number | the element, or `NIL` when it has not been written |
| `=` | writable target of the same type, or `NIL` | the target |

Built-in functions check the types of the arguments they receive and report `Invalid expression.`
when a conversion is not part of their contract. The `str_*` family in [Built-in
Functions](Builtin-Functions) is the way to turn a number into text and `load_*`/`save_*` is the way
to move arrays to and from CSV.

## Truthiness

Conditions (`if`, `elif`, `while`, `for`), and the logical operators, reduce any value to a logic
value with this table:

| Value | True when | Examples |
| --- | --- | --- |
| `NIL` | never | `if (NIL)` is false |
| number | `x <= -1e-8` or `x >= 1e-8` | `0` and `1e-9` are false, `-5` is true |
| string | equal to `"yes"` or `"true"`, ignoring case | `"yes"`, `"TRUE"` true; `"1"`, `""`, `"hello"` false |
| array | it has at least one item | `array(0)` false, `array(2, 0, 0)` true |
| image | the image is not null | a successful `load_image` is true |

The string rule surprises most newcomers: text is *not* true just because it is non-empty. The full
list of consequences, including the absence of short-circuit evaluation in `&&` and `||`, is in
[Language: Expressions and Operators](Language-Expressions-and-Operators#logic-and-truthiness).

## Printing a value

`print()` and its variants show each type differently, which is handy while debugging:

```c
print(NIL);                     // (nothing, followed by a newline)
print(1 / 3);                   // 0.333333
print("text");                  // text
print(load_image("a.png"));     // Image: 640x480 (the size of the loaded picture)
print(array(3, 1, 2, 3));       // { 1, 2, 3 }
print(matrix(2, 2, 1, 2, 3, 4));// { { 1, 2 }, { 3, 4 } }
```

Unwritten array slots print as an empty field: `array(4, 1, 2)` shows `{ 1, 2, ,  }`.

## Errors you can hit

| Message | Cause |
| --- | --- |
| `Variable has already existed.` | The name is already declared in the same scope. |
| `Cannot find variable.` | The name was never declared, or the declaration is in a block that already ended. |
| `Invalid expression.` | Assignment type mismatch, write-protected target, unsupported operand types, or a bad index. |
| `Unrecognised character '@' in script at r:c` | The lexer met a character that is not part of the language (a stray `@`, `#`, `?`, ...). |
| `Operator has no non-before-param form.` | A reserved word was used where a value was expected, for example `var if = 1;`. |

## See also

* [Script Language](Script-Language) — statements, program structure and the differences from C
* [Language: Expressions and Operators](Language-Expressions-and-Operators) — precedence, literals
* [Language: Control-Flow](Language-Control-Flow) — the statements that consume these conditions
* [Language: Functions](Language-Functions) — parameters (which are references) and return values
* [Language: Arrays and Matrices](Language-Arrays-and-Matrices) — the array type in depth
