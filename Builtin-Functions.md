# Built-in Functions

FIN-script ships **114** built-in functions, grouped into 7 categories. This page is generated from the `finExecSysFuncRegItem` metadata in the `finExecFunc*.cpp` sources, so the prototype and the description always match the code that runs.

## How to read a prototype

| Notation | Meaning |
| --- | --- |
| `name (a, b)` | `a` and `b` are the declared parameters, in order. |
| `name (a[, b])` or `name (a[, b, c])` | The bracketed parameters are optional. |
| `name (...)` | The function accepts any number of extra arguments (`print`, for example). |
| `name (a, ...)` | `a` is named, everything after it is passed through (plotting, `run_function`). |

Two rules apply to every function:

* **Extra arguments are allowed.** A call may pass more values than the prototype declares; inside a function body they are reachable with `ext_arg(idx)` and `ext_arg_count()`. Built-ins use them directly (for example `array(n, ...)` copies the extra values into the new array).
* **Arguments are bound by reference.** A parameter is a link to the caller's variable, so assigning to a parameter changes the caller's variable as well.

## Categories

| Category | Functions | Source file |
| --- | ---: | --- |
| [Figuring](#figuring) | 21 | `finExecFuncFiguring.cpp` |
| [Plotting](#plotting) | 8 | `finExecFuncPlot.cpp` |
| [Matrix](#matrix) | 29 | `finExecFuncMatrix.cpp` |
| [String Operations](#string-operations) | 11 | `finExecFuncString.cpp` |
| [Mathematics](#mathematics) | 29 | `finExecFuncMath.cpp` |
| [System](#system) | 9 | `finExecFuncSystem.cpp` |
| [File Operations](#file-operations) | 7 | `finExecFuncFile.cpp` |

## Figuring

Drawing primitives, colors and the figure/graph configuration accessors. Every call appends an object to the current figure, so the style written by `write_fig_config()` at the moment of the call is what that object keeps.

| Function | Prototype | Description |
| --- | --- | --- |
| `clear_fig` | `clear_fig ()` | Clear all the figure objects on the panel. |
| `draw_dot` | `draw_dot (cx, cy)` | Draw a dot at given position on the panel. |
| `line` | `line (x1, y1, x2, y2)` | Draw a line at given start and end positions on the panel. |
| `polyline` | `polyline (x1, y1, x2, y2, ...)` | Draw multiple continuous lines at given positions on the panel. |
| `polyline_mat` | `polyline_mat (xary, yary)` | Draw multiple continuous lines at given positions on the panel. The points are assigned with two arrays of x and y coordinates or a matrix with two columns. |
| `rect` | `rect (cx, cy, w, h, [rad])` | Draw a rectangle with the central position, size and optional sloping radian. |
| `polygon` | `polygon (x1, y1, x2, y2, ...)` | Draw a polygon with the vertexes listed in the argument list. |
| `polygon_mat` | `polygon_mat (xary, yary) or polygon_mat(xymat)` | Draw a polygon at given positions on the panel. The points are assigned with two arrays of x and y coordinates or a matrix with two columns. |
| `circle` | `circle (cx, cy, r)` | Draw a circle with center position and radius. |
| `ellipse` | `ellipse (cx, cy, lr, sr[, rad])` | Draw an ellipse with center position, the radius in x and y coordinates, and optional the radian of slope. |
| `draw_text` | `draw_text (text, cx, cy[, rad, sc])` | Draw text at given position on the panel. |
| `draw_pinned_text` | `draw_pinned_text (text, cx, cy[, rad, sc])` | Draw pinned text at given position on the panel. |
| `draw_image` | `draw_image (image, cx, cy[, rad, sx, sy])` | Draw an image at given position on the panel. A relative file path is resolved against the directory of the running script. |
| `draw_pinned_image` | `draw_pinned_image (image, cx, cy[, rad, sx, sy])` | Draw a pinned image at given position on the panel. A relative file path is resolved against the directory of the running script. |
| `axis` | `axis (sx, sy, tx, ty, rx1, rx2, ry1, ry2)` | Add axis object with optional parameters. |
| `line3d` | `line3d (x1, y1, z1, x2, y2, z2)` | Draw a 3D line between two points. |
| `named_color` | `named_color (colorname)` | Return color value by name. |
| `read_fig_config` | `read_fig_config (cfgname)` | Read figure configuration by name. |
| `write_fig_config` | `write_fig_config (cfgname, value)` | Write figure configuration by name. |
| `read_graph_config` | `read_graph_config (cfgname)` | Read graph configuration by name. |
| `write_graph_config` | `write_graph_config (cfgname, value)` | Write graph configuration by name. |

## Plotting

Curve plotting. The plotted function is always named by a **string** and may be either a built-in function or one defined in the script; the arguments after the function name are bound to the remaining parameters of that function ([Finite sampling](#sampling-details)).

| Function | Prototype | Description |
| --- | --- | --- |
| `plot_dots` | `plot_dots (xary, yary)` | Plot the dots on graph panel with the given point list. |
| `plot_line` | `plot_line (xary, yary)` | Plot the continuous lines on graph panel with the given point list. |
| `plot_stream` | `plot_stream (xary, yary)` | Plot the continuous lines on graph panel with the given point list. The generated lines will be spitted by the invalid points. |
| `plot_scatter` | `plot_scatter (xary, yary)` | Plot the continuous lines on graph panel with the given point list. The lines are generated by connecting the adjacent points on the geometrical positions. |
| `plot_function` | `plot_function (x1, x2, func, ...)` | Plot the function figure on graph panel between the given two virables (x1 and x2). The function is given by its name as a string, which can be internal function or defined in script code. It requires that the first argument of the plotted function is the plotting variable x, and other arguments of the plotted function is given following the function name in the argument list. |
| `plot_polar` | `plot_polar (rad1, rad2, func, ...)` | Plot the polar function figure on graph panel between the given two radians (rad1 and rad2). The polar function is given by its name as a string, which can be internal function or defined in script code. It requires that the first argument of the plotted polar function is the plotting radian, and other arguments of the plotted function is given following the function name in the argument list. |
| `plot_parametric` | `plot_parametric (t1, t2, func, ...)` | Plot the parametric function group figure on graph panel between the given two parameter values (t1 and t2). The parametric function group is formatted as a script function, whose return value is an array return two numerical value from each sub-function. The plotted function is given by its name as a string, which can be internal function or defined in script code. It requires that the first argument of the plotted function is the plotting parameter variable, and other arguments of the plotted function is given following the function name in the argument list. |
| `plot_equation` | `plot_equation (x1, x2, y1, y2, func, ...)` | Plot the 2D equation figure on graph panel in an rectangle region (x1, y1)-(x2, y2). The figure shows the curve whose points satisfy the equation func(x, y) = 0. The plotted function is given by its name as a string, which can be internal function or defined in script code. It requires that the first two arguments of the plotted function are the plotting variables, and other arguments of the plotted function is given following the function name in the argument list. |

## Matrix

Array, vector and matrix construction and arithmetic. An array is a one-dimensional list of values, a matrix is an array of equally sized numeric row arrays, and a vector is a plain numeric array.

| Function | Prototype | Description |
| --- | --- | --- |
| `array` | `array (n, ...)` | Generate an N-dimension array/vector with the given arguments. |
| `vector` | `vector (n, ...)` | Generate an N-dimension vector/array with the given arguments. |
| `matrix` | `matrix (row, col, ...)` | Generate a matrix whose size is (row x col). The elements are given in the argument list following row and col. |
| `matrix2array` | `matrix2array (mat)` | Convert the given matrix into an array/vector. |
| `matrix2vector` | `matrix2vector (mat)` | Convert the given matrix into a vector/array. |
| `array_cut` | `array_cut (ary, from, to)` | Pick a sub-array form the given array. |
| `vec_cut` | `vec_cut (vec, from, to)` | Get a lower dimensioned vector from the given vector. |
| `array_join` | `array_join (ary, ...)` | Join several arrays/vectors into a unified one. |
| `vec_join` | `vec_join (vec, ...)` | Join several vectors/arrays into a unified one. |
| `array_size` | `array_size (ary)` | Get the size of the given array. |
| `array_neg` | `array_neg (ary)` | Returns a new array whose elements are the negative of the corresponding ones in the given array. |
| `vec_neg` | `vec_neg (vec)` | Returns a reversed copy of the given vector. |
| `array_add` | `array_add (ary1, ary2)` | Returns a new array whose elements are the summation of the corresponding elements of the give two arrays. |
| `vec_add` | `vec_add (vec1, vec2)` | Returns the summation of the two given vectors. |
| `array_sub` | `array_sub (ary1, ary2)` | Returns a new array whose elements are the difference of the corresponding elements of the give two arrays. |
| `vec_sub` | `vec_sub (vec1, vec2)` | Returns the difference of the two given vectors. |
| `array_sum` | `array_sum (ary)` | Returns the summation of all elements in the given array. |
| `array_avg` | `array_avg (ary)` | Returns the average value of all elements in the given array. |
| `vec_dim` | `vec_dim (vec)` | Returns the dimension of the given vector. |
| `vec_norm` | `vec_norm (ary)` | Returns the Euclidean norm (L2) of the given vector. |
| `vec_norm_1` | `vec_norm_1 (ary)` | Returns the L1 norm of the given vector. |
| `vec_norm_p` | `vec_norm_p (ary, p)` | Returns the Lp norm of the given vector with order p. |
| `vec_norm_inf` | `vec_norm_inf (ary)` | Returns the infinity norm (max absolute value) of the given vector. |
| `vec_normalize` | `vec_normalize (ary)` | Returns a normalized copy of the given vector. |
| `vec_dot` | `vec_dot (ary1, ary2)` | Returns the dot product of two vectors. |
| `mat_transpose` | `mat_transpose (mat)` | Returns the transpose of the given matrix. |
| `mat_add` | `mat_add (mat1, mat2)` | Returns a new matrix which is the element-wise sum of the two given matrices. |
| `mat_sub` | `mat_sub (mat1, mat2)` | Returns a new matrix which is the element-wise difference of the two given matrices. |
| `mat_dot` | `mat_dot (mat1, mat2)` | Returns the matrix product of the two given matrices. |

## String Operations

String inspection and conversion. `chr_*` reads the code of the first character, `*_chr` builds a one-character string from a code.

| Function | Prototype | Description |
| --- | --- | --- |
| `str_len` | `str_len (str)` | Get the length or the number of characters of a given string. |
| `str_left` | `str_left (str, len)` | Get the left part of a given string with the given length. If the string length is smaller than the expected length, the whole string is returned. |
| `str_right` | `str_right (str, len)` | Get the right part of a given string with the given length. If the string length is smaller than the expected length, the whole string is returned. |
| `str_mid` | `str_mid (str, pos, len)` | Get the sub-string of a given string with the given starting position and length. If the left length is smaller than the expected length from the starting position, all the characters rangingfrom the starting position to the end will be returned. |
| `str_find` | `str_find (str,substr[,from,case])` | Find the sub-string inside a given string, and return the very first index of the sub-string inside a string. There are two optional arguments, which 'from' gives the starting position of searching, and the boolean value 'case' indicates whether case sensitive. |
| `str_bk_find` | `str_bk_find (str,substr[,from,case])` | Find the sub-string inside a given string, and return the very last index of the sub-string inside a string. There are two optional arguments, which 'from' gives the starting position of searching, and the boolean value 'case' indicates whether case sensitive. |
| `str_trim` | `str_trim (str)` | Return a sub-string of the input, whose white-spaces are remove at the beginning and the end. |
| `chr_unicode` | `chr_unicode (chr)` | Return the unicode of the given character. If a string is given as argument, only the unicode of the first character is returned. |
| `chr_ascii` | `chr_ascii (chr)` | Return the ASCII code of the given character. If a string is given as argument, only the ASCII code of the first character is returned. |
| `unicode_chr` | `unicode_chr (code)` | Return the character corresponding to the given unicode in numerical variable. |
| `ascii_chr` | `ascii_chr (code)` | Return the character corresponding to the given ASCII code in numerical variable. |

## Mathematics

Scalar mathematics plus the named curve and implicit-equation formulas used by the plotting functions. Angles are always in radians.

| Function | Prototype | Description |
| --- | --- | --- |
| `abs` | `abs (num)` | Get the abstractive value of given number. |
| `sig` | `sig (num)` | Get the signature of given number. |
| `sin` | `sin (rad)` | The mathematical function -- sin. |
| `cos` | `cos (rad)` | The mathematical function -- cos. |
| `tan` | `tan (rad)` | The mathematical function -- tan. An alias of tg. |
| `tg` | `tg (rad)` | The mathematical function -- tg. An alias of tan. |
| `cot` | `cot (rad)` | The mathematical function -- cot. An alias of ctg. |
| `ctg` | `ctg (rad)` | The mathematical function -- ctg. An alias of cot. |
| `sec` | `sec (rad)` | The mathematical function -- sec. |
| `csc` | `csc (rad)` | The mathematical function -- csc. |
| `ln` | `ln (base)` | The mathematical function -- ln. |
| `log` | `log (idx, base)` | The mathematical function -- log. |
| `linear` | `linear (x, a, b)` | The 2D analytic geometry function -- Linear equation. |
| `quadratic` | `quadratic (x, a, b, c)` | The 2D analytic geometry function -- Quadratic equation. |
| `frequency_curve` | `frequency_curve (x)` | The 2D analytic geometry function -- Frequency curve. |
| `parm_circle` | `parm_circle (t, r)` | The 2D parametric equation -- Circle. |
| `parm_ellipse` | `parm_ellipse (t, a, b)` | The 2D parametric equation -- Ellipse. |
| `parm_general_ellipse` | `parm_general_ellipse (t, a, b, xc, yc, phi)` | The 2D parametric equation -- General Ellipse. |
| `parm_hyperbola` | `parm_hyperbola (t, a, b, h, k)` | The 2D parametric equation -- Hyperbola. |
| `parm_hyperbola_rational` | `parm_hyperbola_rational (t, a, b, h, k)` | The 2D parametric equation -- Rational Hyperbola. |
| `parm_astroid` | `parm_astroid (t, a)` | The 2D parametric equation -- Astroid. |
| `parm_lissajous` | `parm_lissajous (t, a, b, kx, ky)` | The 2D parametric equation -- Lissajous Curve. |
| `parm_involute` | `parm_involute (t, r)` | The 2D parametric equation -- Involute Curve. |
| `parm_cycloid` | `parm_cycloid (t, r)` | The 2D parametric equation -- Cycloid. |
| `parm_hypotrochoid` | `parm_hypotrochoid (t, R, r, d)` | The 2D parametric equation -- Hypotrochoid. |
| `parm_butterfly` | `parm_butterfly (t)` | The 2D parametric equation -- Butterfly Curve. |
| `eq2d_circle` | `eq2d_circle (x, y, r)` | The 2D analytic geometry function -- Circle. |
| `eq2d_ellipse` | `eq2d_ellipse (x, y, a, b)` | The 2D analytic geometry function -- Ellipse. |
| `eq2d_hyperbola` | `eq2d_hyperbola (x, y, a, b)` | The 2D analytic geometry function -- Hyperbola. |

## System

Reflection helpers (extra arguments, call stack), dynamic invocation and console output. `print*()` writes to the process output, which makes it most useful in console mode.

| Function | Prototype | Description |
| --- | --- | --- |
| `run_function` | `run_function (funcname, ...)` | Invoke a given function along with a sequence of arguments. |
| `ext_arg` | `ext_arg (idx)` | Get the extended variable at the given index of the current function invocation. |
| `ext_arg_count` | `ext_arg_count ()` | Get the number of extended arguments of the current function invocation. |
| `call_stack_count` | `call_stack_count ()` | Get the number of functions in call stack of the current function invocation. |
| `call_stack` | `call_stack ()` | Get function names in current call stack as a string array variable. |
| `print` | `print (...)` | Output the strings, numbers, or arrays into the standard output device. Each print will create a singal line in output, and is allowed contains multiple variables to print. The default print is under the output level 'INFO'. |
| `print_info` | `print_info (...)` | Output the strings, numbers, or arrays into the standard output device under the output level 'INFO'. Each print will create a singal line in output, and is allowed contains multiple variables to print. |
| `print_warn` | `print_warn (...)` | Output the strings, numbers, or arrays into the standard output device under the output level 'WARN'. Each print will create a singal line in output, and is allowed contains multiple variables to print. |
| `print_err` | `print_err (...)` | Output the strings, numbers, or arrays into the standard error output device under the output level 'ERROR'. Each print will create a singal line in output, and is allowed contains multiple variables to print. |

## File Operations

Image and CSV input/output. A relative path is resolved against the directory of the running script, not against the current working directory.

| Function | Prototype | Description |
| --- | --- | --- |
| `load_image` | `load_image (fn)` | Load an image from the given file path. A relative path is resolved against the directory of the running script. |
| `load_numerical_csv` | `load_numerical_csv (fn)` | Load a numerical array from a Comma-Separated Values (CSV) file. The returned array may be one or two dimensions based on the number of rows or columns in the file. A NULL item will be placed if the corresponding data item is not a number. A relative path is resolved against the directory of the running script. |
| `load_string_csv` | `load_string_csv (fn)` | Load a text array from a Comma-Separated Values (CSV) file. The returned array may be one or two dimensions based on the number of rows or columns in the file. A relative path is resolved against the directory of the running script. |
| `load_auto_csv` | `load_auto_csv (fn)` | Load an array from a Comma-Separated Values (CSV) file. The returned array may be one or two dimensions based on the number of rows or columns in the file. The data type of each array item depends on the contents of the corresponding data item in the file. If the data is a number, the data item will be set as a numerical variable; otherwise, a string variable or a NULL variable will be set. A relative path is resolved against the directory of the running script. |
| `save_numerical_csv` | `save_numerical_csv (fn, ary)` | Save a numerical array to a Comma-Separated Values (CSV) file. A NULL item will be placed if the corresponding data item is not a number. A relative path is resolved against the directory of the running script. |
| `save_string_csv` | `save_string_csv (fn, ary)` | Save a string array to a Comma-Separated Values (CSV) file. If an array item is not string, it will be converted to string if possible before write into the file. A relative path is resolved against the directory of the running script. |
| `save_auto_csv` | `save_auto_csv (fn, ary)` | Save an array to a Comma-Separated Values (CSV) file. The data type of an array item will be recognized automatically. A relative path is resolved against the directory of the running script. |

## Sampling details

`plot_function`, `plot_polar`, `plot_parametric` and `plot_equation` sample the function named by their string argument over the interval given by the numeric arguments. A sampling point that produces an invalid value (for example `0 / 0`) is skipped; `plot_stream` splits the line there instead of drawing across the gap.

## See also

* [Built-in Constants](Builtin-Constants)
* [Script Language](Script-Language)
* [Language: Expressions and Operators](Language-Expressions-and-Operators)
* [Getting Started](Getting-Started)
