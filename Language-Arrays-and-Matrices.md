# Language: Arrays and Matrices

An array is the only container in FIN-script: a one-dimensional list whose items are themselves
values of any type. Nest arrays and the result is a vector, a matrix, or a table of higher rank.
There is no separate matrix type and no array literal syntax — arrays are built by the `array`,
`vector` and `matrix` functions, by the CSV loaders, or by writing to an index.

```c
var xs = array(3, -1, 0, 1);
var ys = array(3, 1, 0, 1);
plot_dots(xs, ys);
```

## Creating arrays

### `array(n, ...)` and `vector(n, ...)`

`n` is the number of elements to create; the values that follow fill it from index `0`:

```c
var a = array(3, 10, 20, 30);   // { 10, 20, 30 }
var b = array(1, 2, 3);         // { 2 }        n = 1, so only the first value is kept
var c = array(0, 10, 20);       // { }          n = 0, an empty array
var e = array();                // { }          no count and no values
```

Rules worth knowing:

* `n` is truncated towards zero, so `array(2.7, 1, 2, 3)` has two items.
* Surplus values are dropped; missing values stay `NIL`: `array(4, 1, 2)` is `{ 1, 2, ,  }`.
* A negative `n` means "no count": every trailing value is copied, so `array(-1, 10, 20)` is
  `{ 10, 20 }`.
* `vector` is an exact alias of `array`; the name documents intent and reads better for geometry.

### `matrix(rows, cols, ...)`

`matrix` fills a `rows × cols` table **row by row**:

```c
var m = matrix(2, 3, 1, 2, 3, 4, 5, 6);
print(m);                        // { { 1, 2, 3 }, { 4, 5, 6 } }
```

Pass `rows * cols` values, because a row that receives no values is left as `NIL` rather than
becoming an array of `NIL`s — and such a value is no longer a valid matrix for the plotting
functions. `matrix(0, n)` produces an empty array.

### Growing by index

Assigning to an index of an `NIL` variable creates the array and fills the gap with `NIL`:

```c
var t;
t[2] = 9;
array_size(t)                    // 3
t                                // { , , 9 }
```

### From files and from calculations

`load_numerical_csv`, `load_string_csv` and `load_auto_csv` return one- or two-dimensional arrays
depending on the file; the image and CSV functions are listed in [Built-in
Functions](Builtin-Functions). The `parm_*` mathematical functions return a two-element array
`{ x, y }`, which is the shape `plot_parametric` expects from the function it samples.

## Reading and writing elements

```c
var a = array(3, 10, 20, 30);
print(a[0], a[2]);               // 10 30
a[1] = 21;
print(a);                        // { 10, 21, 30 }
print(a[1] + a[2]);              // 51, the elements are ordinary numbers
```

| Rule | Behaviour |
| --- | --- |
| Index type | Numeric. A fractional index is truncated: `a[1.9]` reads `a[1]`. |
| Negative index | Runtime error `Invalid expression.` |
| Non-numeric index (e.g. `a["k"]`) | Runtime error `Invalid expression.` |
| Index on a number or string | Runtime error `Invalid expression.`; strings are not indexable. |
| Reading past the end | The array grows to `index + 1` and the new item reads as `NIL`. |
| Writing past the end | The array grows in the same way and the value is stored. |
| Nested access | `m[i][j]` works on arrays of arrays; `m[i]` must already be an array. |

Reading past the end quietly growing the array is convenient for building tables, but it also means
a typo in an index cannot be detected from the value alone — check `array_size` when in doubt:

```c
var a = array(2, 1, 2);
var v = a[5];                    // NIL
array_size(a)                    // 6 now, not 2
```

## Copy, reference and equality

Assignment copies the whole array, so the two variables are independent afterwards:

```c
var a = array(2, 1, 2);
var b = a;
b[0] = 99;
print(a[0], b[0]);               // 1 99
```

Function parameters behave differently: they alias the caller's variable, so a function that writes
`a[0]` changes the array it was given. See [Language: Functions](Language-Functions#parameters-are-references).

`==` and `<>` compare arrays by value, element by element (and recursively for nested arrays):

```c
array(2, 1, 2) == array(2, 1, 2)        // 1
array(2, 1, 2) == array(2, 1, 3)        // 0
```

An array is true in a condition when it has at least one item, no matter what the items are:

```c
if (array(2, 0, 0)) { print("true"); }  // true
if (array(0)) { print("true"); }        // never runs
```

There are no arithmetic operators for arrays: `a + 1`, `a * 2` and `a + b` are all
`Invalid expression.` Use the element-wise functions below instead.

## Function reference

The complete prototypes are in [Built-in Functions](Builtin-Functions); this table is the working
subset you need for arrays.

| Task | Functions |
| --- | --- |
| Construct | `array (n, ...)`, `vector (n, ...)`, `matrix (row, col, ...)` |
| Shape and size | `array_size (ary)`, `vec_dim (vec)`; the `array_size` of a matrix is its number of rows |
| Convert | `matrix2array (mat)`, `matrix2vector (mat)` — flatten a matrix row by row |
| Slice and combine | `array_cut (ary, from, to)` (from inclusive, to exclusive), `array_join (ary, ...)`, `vec_cut`, `vec_join` |
| Element-wise | `array_neg`, `array_add`, `array_sub`, `vec_neg` (sign flip), `vec_add`, `vec_sub` |
| Reduce | `array_sum`, `array_avg` |
| Vector maths | `vec_norm` (L2), `vec_norm_1`, `vec_norm_p (v, p)`, `vec_norm_inf`, `vec_normalize`, `vec_dot` |
| Matrix maths | `mat_transpose`, `mat_add`, `mat_sub`, `mat_dot` |
| Draw from coordinates | `polyline_mat (xary, yary)` or `polyline_mat (xymat)`, `polygon_mat`, `plot_dots`, `plot_line`, `plot_stream`, `plot_scatter` |

```c
var a = array(3, 1, 2, 3);
array_cut(a, 1, 2)               // { 2 }
array_join(a, array(2, 7, 8))    // { 1, 2, 3, 7, 8 }
array_add(a, array(3, 10, 20, 30))   // { 11, 22, 33 }
array_sum(a)                     // 6
array_avg(a)                     // 2

var v = vector(3, 3, 4, 0);
vec_norm(v)                      // 5
vec_dim(v)                       // 3
vec_dot(v, v)                    // 25
```

Size mismatches are errors, not truncations: `array_add` with arrays of different lengths, or
`mat_dot` with incompatible inner dimensions, stops the script.

## Matrices in practice

A matrix is a rectangular numeric array, and that shape is what the "matrix with two columns"
variants of the drawing helpers expect. Building points as rows keeps a figure data-driven:

```c
clear_fig();
axis();

var triangle = matrix(3, 2, -2, -2, 2, -2, 0, 2);
polygon_mat(triangle);
```

The same data in two parallel arrays is equally valid and is what the column-wise form takes:

```c
clear_fig();
axis();

var xs = array(3, -2, 2, 0);
var ys = array(3, -2, -2, 2);
polyline_mat(xs, ys);
```

Because the plotting and drawing functions test the shape of what they receive, a table with ragged
rows, or rows left as `NIL`, is rejected. `matrix2array` flattens a clean matrix into the pair-list
form when a function wants a flat sequence:

```c
matrix2array(matrix(2, 2, 1, 2, 3, 4))     // { 1, 2, 3, 4 }
```

## Errors you can hit

| Message | Cause |
| --- | --- |
| `Invalid expression.` | Index is not numeric, is negative, or the operand is not an array; also array arithmetic. |
| `Cannot find variable.` | The array variable is out of scope. |
| `Execute function failed.` | A matrix/array helper rejected its input; the specific reason (`Input arrays have different lengths.`, `Matrix inner dimensions mismatch.`) is written to the diagnostic stream. |

## See also

* [Language: Variables and Types](Language-Variables-and-Types) — the array type in the type table
* [Language: Functions](Language-Functions) — why arrays passed to functions are shared
* [Language: Expressions and Operators](Language-Expressions-and-Operators#index-operator) — indexing rules
* [Built-in Functions](Builtin-Functions) — full prototypes for every array and matrix function
* [Getting Started](Getting-Started) — a first figure and how to render it
