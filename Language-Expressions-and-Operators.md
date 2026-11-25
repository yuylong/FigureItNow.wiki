# Language: Expressions and Operators

An expression computes a value. Expressions appear as statements (`x = 2 * y;`), as conditions
(`if (x > 0)`), as arguments and as the body of a function. This page lists every operator the
runtime knows about, in precedence order, with the exact evaluation rules used by
`finExecOperartorCalc`.

## Literals

| Kind | Syntax | Notes |
| --- | --- | --- |
| Number | `1`, `-55`, `0.25`, `3.14e+3`, `6.28e-2` | 64-bit `double`. No hexadecimal or binary form. |
| String | `"hello"`, `"Figure 1"` | Escapes: `\n`, `\t`, `\\`, `\"`. An unescaped newline ends the string. |
| Logic | none | A logic value is the number `0` or `1`. |
| Null | none | `NIL` is a constant, not a literal: `var x = NIL;` |

Boolean conditions are therefore written with numbers, comparisons, or logic operators.

## Operators at a glance

Precedence level 1 binds tightest; level 13 binds loosest.

| Level | Operators | Associativity |
| ---: | --- | --- |
| 1 | `( )` grouping, `[ ]` index | — |
| 2 | postfix `!` (factorial) | left-to-right |
| 3 | postfix `++` `--` | left-to-right |
| 4 | unary `+` `-`, prefix `++` `--`, prefix `!`, `~~`, `~` | right-to-left |
| 5 | `^` (power) | **left**-to-right |
| 6 | `*` `/` `%` | left-to-right |
| 7 | `+` `-` | left-to-right |
| 8 | `&` `\|` `$` (bitwise) | left-to-right |
| 9 | `==` `<>` `!=` `>` `<` `>=` `<=` | left-to-right |
| 10 | `&&`, `$$` (logical) | left-to-right |
| 11 | `\|\|` | left-to-right |
| 12 | `=` assignment | right-to-left |
| 13 | `,` comma | left-to-right |

Prefix `!` and postfix `!` share one token: the parser rewrites it to **logical NOT** when it has
no left operand and keeps it as **factorial** when it follows one.

## Complete operator table

The runtime dispatch table `finExecOperartorCalc` holds exactly these 32 entries. A few of them
are internal forms the parser produces, which is why the count is larger than the number of
distinct tokens you can type.

| # | Token | Runtime kind (`finLexNode::Operator`) | Form | Level | Associativity | Meaning |
| ---: | --- | --- | --- | ---: | --- | --- |
| 1 | `( )` | `OP_L_RND_BRCKT` | grouping | 1 | — | Evaluate the inside first; also the argument list of a call. |
| 2 | `+` | `OP_ADD` | `E1 + E2` | 7 | left | Numeric addition, or string concatenation. |
| 3 | `-` | `OP_SUB` | `E1 - E2` | 7 | left | Numeric subtraction. |
| 4 | `*` | `OP_MUL` | `E1 * E2` | 6 | left | Numeric multiplication. |
| 5 | `/` | `OP_DIV` | `E1 / E2` | 6 | left | Numeric division. `1 / 0` is `inf`, `0 / 0` is `NaN`. |
| 6 | `+` | `OP_POSITIVE` | `+E` | 4 | right | Keep the sign of the operand. |
| 7 | `-` | `OP_NEGATIVE` | `-E` | 4 | right | Reverse the sign of the operand. |
| 8 | `++` | `OP_ACCUMLT` | `E++` | 3 | left | Postfix increment; the expression keeps the old value. |
| 9 | `++` | `OP_ACCUMLT_2` | `++E` | 4 | right | Prefix increment (internal form produced from `++E`). |
| 10 | `--` | `OP_DESCEND` | `E--` | 3 | left | Postfix decrement; the expression keeps the old value. |
| 11 | `--` | `OP_DESCEND_2` | `--E` | 4 | right | Prefix decrement (internal form produced from `--E`). |
| 12 | `%` | `OP_MOD` | `E1 % E2` | 6 | left | Floor-based remainder: `E1 - floor(E1 / E2) * E2`. |
| 13 | `^` | `OP_POWER` | `E1 ^ E2` | 5 | left | Raise to a power. |
| 14 | `!` | `OP_FACTORI` | `E!` | 2 | left | Factorial of `floor(E)`. Rewritten to logical NOT in prefix position. |
| 15 | `=` | `OP_LET` | `E1 = E2` | 12 | right | Assign; the result is the assigned left value. |
| 16 | `==` | `OP_EQUAL` | `E1 == E2` | 9 | left | Value equality (numbers or strings). Yields `0` / `1`. |
| 17 | `>` | `OP_GRT` | `E1 > E2` | 9 | left | Numeric greater-than. Yields `0` / `1`. |
| 18 | `<` | `OP_LES` | `E1 < E2` | 9 | left | Numeric less-than. Yields `0` / `1`. |
| 19 | `<>` or `!=` | `OP_NONEQUAL` | `E1 <> E2` | 9 | left | Value inequality. Yields `0` / `1`. |
| 20 | `>=` | `OP_GRT_EQ` | `E1 >= E2` | 9 | left | Numeric greater-or-equal. Yields `0` / `1`. |
| 21 | `<=` | `OP_LES_EQ` | `E1 <= E2` | 9 | left | Numeric less-or-equal. Yields `0` / `1`. |
| 22 | `~~` (or prefix `!`) | `OP_LOGIC_NOT` | `~~E` | 4 | right | Logical NOT. Yields `0` / `1`. |
| 23 | `&&` | `OP_LOGIC_AND` | `E1 && E2` | 10 | left | Logical AND (**not** short-circuiting). |
| 24 | `\|\|` | `OP_LOGIC_OR` | `E1 \|\| E2` | 11 | left | Logical OR (**not** short-circuiting). |
| 25 | `$$` | `OP_LOGIC_XOR` | `E1 $$ E2` | 10 | left | Logical exclusive-or. Yields `0` / `1`. |
| 26 | `[ ]` | `OP_ACCESS` | `E1[E2]` | 1 | — | Array element access; `E2` is a numeric index. |
| 27 | `[` | `OP_L_SQR_BRCKT` | index grouping | 1 | — | The bracket half of the index operator. |
| 28 | `,` | `OP_COMMA` | `E1, E2` | 13 | left | Evaluate left to right; the value is the **last** operand. |
| 29 | `~` | `OP_BIT_NOT` | `~E` | 4 | right | Bitwise complement over unsigned 32-bit. |
| 30 | `&` | `OP_BIT_AND` | `E1 & E2` | 8 | left | Bitwise AND over unsigned 32-bit. |
| 31 | `\|` | `OP_BIT_OR` | `E1 \| E2` | 8 | left | Bitwise OR over unsigned 32-bit. |
| 32 | `$` | `OP_BIT_XOR` | `E1 $ E2` | 8 | left | Bitwise XOR over unsigned 32-bit. |

## Arithmetic

```c
var a = 7, b = 3;
a + b       // 10
a - b       // 4
a * b       // 21
a / b       // 2.3333333333333335
a % b       // 1
-7 % 3      // 2      remainder follows floor(), not C truncation
7 % -3      // -2
2 ^ 10      // 1024
5!          // 120
2.9!        // 2      the operand is floored first
```

`^` is **left-associative**, unlike mathematical notation, so `2 ^ 3 ^ 2` is `(2 ^ 3) ^ 2` = `64`,
not `512`.

Unary signs bind tighter than `^`, so `-2 ^ 2` is `(-2) ^ 2` = `4`. Write `0 - 2 ^ 2` to get `-4`.

Division never raises an error: `1 / 0` yields `inf` and `0 / 0` yields `NaN`. `NaN` is what the
plotting functions treat as "no sample here".

### `+` and strings

| Left | Right | Result |
| --- | --- | --- |
| number | number | numeric sum |
| string | string | concatenation |
| string | number | the number is formatted and appended (`"x" + 1` → `"x1"`) |
| number | string | **runtime error** `Invalid expression.` |

Put the string on the left when mixing text and numbers. There is also no implicit conversion for
the other arithmetic operators: `"12" + 1` is `"121"`, but `"12" * 2` is a runtime error. Use the
`str_*` functions described in [Built-in Functions](Builtin-Functions) to convert explicitly.

## Increment and decrement

```c
var i = 1;
var j = i++;     // j = 1, i = 2   postfix keeps the old value
var k = 1;
var m = ++k;     // m = 2, k = 2   prefix gives the new value
```

Both forms update the variable in place and require a writable left value, so `5++` and `PI++`
are rejected.

## Comparison

Comparisons return the numbers `0` and `1`, and only numeric operands are ordered:

```c
3 > 2          // 1
2 == 2         // 1
2 <> 2         // 0
2 != 3         // 1
1 <= 1         // 1
1 >= 2         // 0
"abc" == "abc" // 1     equality works on strings
"abc" <> "abd" // 1
"abc" < "abd"  // runtime error: relational operators are numeric only
```

Comparisons are ordinary left-associative operators, so chaining does **not** mean "between":

```c
1 < 2 < 3      // (1 < 2) < 3  →  1 < 3  →  1
3 > 2 > 1      // (3 > 2) > 1  →  1 > 1  →  0
```

Use `&&` for "between": `2 > 1 && 2 < 3`.

## Logic and truthiness

`&&`, `||`, `~~` and `$$` convert their operands to a logic value with these rules:

| Operand | Logical value |
| --- | --- |
| `NIL`, unwritten variable | false |
| number | false when `-1e-8 < x < 1e-8`, otherwise true |
| string | true only for `"yes"` or `"true"` (case-insensitive); every other string is false |
| array | true when it contains at least one item |
| image | true when the image is not null |

Consequences worth remembering:

```c
!0             // 1
!1             // 0
~~0.5          // 0    0.5 is "true", so NOT is 0
"yes" && 1     // 1
"hello" && 1   // 0    a non-empty string is NOT automatically true
"" && 1        // 0
12 $ 10        // 6    bitwise XOR (see below), not logic
12 $$ 10       // 1    logical XOR
```

`&&` and `||` evaluate **both** operands before combining them; there is no short circuit, so a
function call on the right still runs when the left side already decides the result:

```c
bump(i) { i = i + 1; return 1; }

var i = 0;
var flag = 0 && bump(i);   // bump still runs: i becomes 1
```

Guard the expensive or unsafe part with a nested `if` instead of relying on the left operand.

## Bitwise operators

Bitwise operands are converted to 32-bit unsigned integers; a negative value is wrapped into the
unsigned range first, and values outside `[-2^31, 2^32 - 1]` raise an overflow error.

```c
12 & 10        // 8
12 | 10        // 14
12 $ 10        // 6
~12            // 4294967283
```

Note the deliberate token split: `&` / `&&`, `|` / `||`, `$` / `$$`, `~` / `~~` are different
operators. `$` is XOR, not a variable sigil.

## Assignment

`=` writes into a left value: a variable, a parameter, or an array element.

```c
var y;
var x = (y = 3);   // x = 3, y = 3   right-associative

var ary;
ary[3] = 9;        // element write, the array grows as needed
```

Rules enforced at run time:

* The receiver must be a writable left value. Constants, function results and literals are
  write-protected: `PI = 3;` fails with `Invalid expression.`
* The receiver must currently be `NIL` or already hold the assigned type. A number variable
  cannot be turned into a string by assignment; declare a new variable instead.
* There is **no compound assignment**. `x += 1`, `x *= 2` and friends are syntax errors
  (`Operator has no non-before-param form.`); write `x = x + 1`.

## Index operator

`E1[E2]` reads an array element. The index is numeric, and the array grows on write:

```c
var ary;
ary[2] = 9;
array_size(ary)   // 3
ary[2]            // 9
```

An element that has never been written reads as `NIL`; most functions reject a `NIL` argument, so
initialise the slots you read.

## Comma operator

The comma evaluates its operands left to right and yields the last one:

```c
var v = (1, 2, 3);   // v = 3
```

The same token is the separator used by declaration lists (`var a = 1, b = 2;`), argument lists and
the vertex lists of `polygon` / `polyline`; only in expression position does it act as the operator
described above.

## A complete example

This is the operator tour from `examples/expressions_strings.fsc`, with the values it produces:

```c
var a = 17, b = 5;
var sum = a + b;              // 22
var diff = a - b;             // 12
var prod = a * b;             // 85
var quot = a / b;             // 3.4
var rem = a % b;              // 2
var pw = 2 ^ 10;              // 1024
var fact = 5!;                // 120
var bits_and = 12 & 10;       // 8
var bits_or  = 12 | 10;       // 14
var bits_xor = 12 $ 10;       // 6
var bits_not = ~12;           // 4294967283
var cmp = (a > b) && (a <> b) || (a == 0);   // 1
var cnt = a;
cnt++;                        // cnt = 18, the expression value is 17
b--;                          // b = 4
```

## See also

* [Script Language](Script-Language)
* [Built-in Constants](Builtin-Constants)
* [Built-in Functions](Builtin-Functions)
* [Getting Started](Getting-Started)
