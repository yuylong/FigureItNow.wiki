# Language: Functions

A function turns a piece of a figure into a reusable, nameable step. Definitions look like C but
carry no return type, and there is no `func` keyword: a name, a parameter list and a block is all it
takes.

```c
factorial(n)
{
    if ( n <= 1 ) { return 1; }
    return n * factorial(n - 1);
}

print(factorial(5));      // 120
```

## Defining a function

```c
name (p1, p2, p3)
{
    ...
}
```

* The parameter list may be empty: `hello() { print("hi"); }`.
* Parameter names behave like local variables of the call; they cannot repeat inside one definition
  (a duplicate reports the not very helpful `Function is redefined.`).
* Definitions are **top-level only**. Writing a definition inside a block, a branch, a loop or
  another function is a compile error (`Flower bracket contains an invalid syntax node type.`), so
  every function is a sibling of the statements that use it.
* There is no overloading, no default-argument syntax and no `static`/`inline`-style modifiers.

## When a definition takes effect

A definition is a statement, and it runs when execution reaches it. Two consequences follow:

```c
print(f(1));              // runtime error: Function name not found.
f(x) { return x + 1; }    // defined only here
```

```c
f(x) { return x + 1; }
print(f(1));              // 2, the definition already ran
```

So define before use, at least textually before the first call that actually runs. Mutual recursion
needs a small trick, because the second function must be defined before the first one is *called*:

```c
/* Ping/pong: define both, then call. */
ping(n) { if (n > 0) { pong(n - 1); } }
pong(n) { if (n > 0) { ping(n - 1); } }

ping(4);                  // fine: both definitions ran before the call
```

Defining the same name twice in the same scope is an error (`Function is redefined.`). Because
lookup walks from the current environment outwards, a user function may **shadow a built-in**:

```c
sin(x) { return 42; }
print(sin(0));            // 42
```

Variables and functions are separate namespaces, so `var sin = 7;` does not disturb `sin(0)`, and a
function may have the same name as a variable.

## Calling a function

A call is `name(argument, ...)`; arguments are ordinary expressions evaluated in the caller's scope.
Calls are expressions, so they can stand alone as a statement (`clear_fig();`) or feed another
expression (`var y = sin(x) * 2;`).

### Parameters are references

When an argument is a writable variable, the parameter is an alias for it, and assigning the
parameter changes the caller's variable:

```c
bump(a) { a = a + 10; }
var v = 1;
bump(v);
print(v);                 // 11
```

When the argument is a literal or the result of an expression, there is nothing to alias, so the
parameter gets a copy and the change stays local. This is also why passing an array into a function
lets the function modify the caller's elements — the alias, not the array, is copied.

Pass a value you want to protect as an expression, for example `bump(v + 0)`.

### Extra arguments

Calling with more arguments than declared is allowed. The extras are available through the system
functions `ext_arg(idx)` and `ext_arg_count()`:

```c
show(a)
{
    print(a, ext_arg_count(), ext_arg(0), ext_arg(1));
}
show(1, 2, 3);            // 1 2 2 3
```

Extra arguments belong to the function that received them; a helper called from inside `show` sees
its own (usually empty) list. Outside any function `ext_arg_count()` returns `-1`. This mechanism
is what lets the plotting functions forward their trailing arguments to the plotted function.

### Missing arguments

Nothing is checked at the call site. A parameter that received no argument was never created, so
*using* it reports `Cannot find variable.`:

```c
two(a, b) { return a + b; }
print(two(1));            // runtime error: Cannot find variable.
```

## Return values

| Form | Result |
| --- | --- |
| `return expr;` | The value of `expr`. |
| `return;` | `NIL`. |
| No `return` executed | The value of the last statement that ran in the function. |

That last rule is worth remembering, because it is easy to rely on by accident:

```c
noret() { print("side effect"); }        // returns NIL (print has no value)
noret2() { var t = "abc"; }              // returns "abc"
noret3() { var t = 5; t = t + 1; }       // returns 6
```

Use an explicit `return` unless you really want this behaviour. `return` works from inside loops and
branches and ends the whole call; `exit` inside a function ends the whole script instead.

## Scope inside a function

Each call gets a fresh environment, so locals do not leak out and do not survive between calls:

```c
f() { var q = 1; return q; }
f();
print(q);                 // runtime error: Cannot find variable.
```

A function may read and write the outer variables that exist when it is called. Lookup is dynamic
in that sense, so a global declared *after* the definition is still visible, as long as it is in
scope at call time:

```c
f() { return g; }
var g = 42;
print(f());               // 42
```

The parameter list shadows outer names of the same name. Because blocks inside a function open their
own scopes, a variable declared in a nested block is not visible further down the function:

```c
h()
{
    if (1) { var inner = 1; }
    return inner;          // runtime error: Cannot find variable.
}
```

## Introspection helpers

| Function | Prototype | Use |
| --- | --- | --- |
| `run_function` | `run_function (funcname, ...)` | Call any function by name, with the trailing arguments. Works for built-ins and user functions. |
| `ext_arg` | `ext_arg (idx)` | Read an extra argument of the current call. |
| `ext_arg_count` | `ext_arg_count ()` | Number of extra arguments (`-1` outside a function). |
| `call_stack_count` | `call_stack_count ()` | Number of function frames currently active. |
| `call_stack` | `call_stack ()` | Active function names as a string array, innermost first. |

```c
sq(x) { return x * x; }
print(run_function("sq", 6), run_function("abs", -3));   // 36 3

inner() { print(call_stack(), call_stack_count()); }
outer() { inner(); }
outer();                                                  // { inner, outer } 2
```

`run_function` is the same mechanism the `plot_*` functions use when they are given a function name
as a string, which is why a plotted function can be either built-in or user-defined.

## Errors you can hit

| Message | Cause |
| --- | --- |
| `Function name not found.` | The call ran before the definition statement did. |
| `Function is redefined.` | The name is defined twice in one scope, or a parameter name repeats. |
| `Cannot find variable.` | A parameter was not supplied, or a local belongs to a block that has ended. |
| `Incomplete function definition.` | The definition is missing its parameter list or body. |
| `Flower bracket contains an invalid syntax node type.` | The definition is nested inside another block or function. |
| `Encounter unhandlable flow control.` | A `goto` inside a function targets a label outside it. |

## See also

* [Script Language](Script-Language) — the statement map
* [Language: Variables and Types](Language-Variables-and-Types) — scope, shadowing, truthiness
* [Language: Control-Flow](Language-Control-Flow) — `return`, `exit`, labels
* [Language: Arrays and Matrices](Language-Arrays-and-Matrices) — passing arrays by reference
* [Built-in Functions](Builtin-Functions) — the `run_function` / `ext_arg` / `call_stack` family
