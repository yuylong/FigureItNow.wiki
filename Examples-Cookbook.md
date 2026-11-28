# Examples Cookbook

This page is organised by **what you want to draw**. Every snippet is a complete script: paste it
into a tab, press **Draw**, or run it from a terminal with `-c`. The repository's
[`examples/`](https://github.com/yuylong/FigureItNow/tree/master/examples) folder contains the same
techniques in ten longer, commented scripts.

## Running a script

```bash
FigureItNow7 -c examples/butterfly.fsc          # writes examples/butterfly.fsc.pdf
FigureItNow7 -c -t PNG examples/plot_data.fsc   # writes examples/plot_data.fsc.png
```

* The output file is the input path with the output suffix appended (`basics_drawing.fsc.pdf`), not a
  replacement of the extension.
* Relative paths passed to `load_image` and to the `*_csv` functions are resolved against the
  **directory of the script**, so an example works from any working directory.
* All diagnostics, and the output of `print`, go to stderr; see [Command Line](Command-Line).

In the GUI, **Draw** re-renders the active tab; exports are in the **File** menu (see
[GUI Guide](GUI-Guide)).

## The shipped examples

| Script | What it demonstrates |
| --- | --- |
| `butterfly.fsc` | The minimal script: `clear_fig`, `axis`, one built-in parametric curve. |
| `basics_drawing.fsc` | Panel/origin/unit setup, the drawing primitives, `named_color`, `draw_text` and `draw_pinned_text`. |
| `expressions_strings.fsc` | `var`, arithmetic, power, factorial, `++`/`--`, bitwise and logic operators, the `str_*` functions. |
| `control_flow.fsc` | `if`/`elif`/`else`, `for`, `while`, `break`/`continue`, changing style inside a loop. |
| `custom_functions.fsc` | User functions, recursion (Koch snowflake, factorial), point arrays, `polygon_mat`. |
| `plot_curves.fsc` | `plot_function` (user and built-in), `plot_polar`, `plot_parametric`, `parm_*` curves. |
| `plot_data.fsc` | Coordinate arrays, `plot_dots`/`plot_line`/`plot_stream`/`plot_scatter`, a CSV round-trip. |
| `matrix_math.fsc` | `vector`/`matrix`/`array`, norms, dot products, `mat_*`, `matrix2array`, matrix-transformed polygon. |
| `figure_styles.fsc` | Colour palette, `dot_size`/`border_color`/`fill_color`, images, `line3d`. |
| `parametric_gallery.fsc` | Built-in `parm_*` curves, `run_function`, `polyline_mat`, labels. |

## Recipes

### Start from a blank canvas

Every script that draws a single figure should begin with `clear_fig()`; it removes the objects left
by the previous run (see [Gotchas](#gotchas)). `axis()` adds the two axes:

```c
clear_fig();
axis();
```

### Set the canvas size, origin and scale

```c
clear_fig();
write_graph_config("panel_size", array(2, 800, 600));
write_graph_config("origin_point", array(2, 400, 300));
write_graph_config("unit_size", 50);
write_graph_config("background_color", named_color("lightGray"));
axis();
write_fig_config("border_color", named_color("navy"));
circle(0, 0, 2);
```

This shows `x ∈ [-8, 8]` and `y ∈ [-6, 6]`. See
[Figure and Graph Configuration](Configuration-Files) for the formula and every key.

### Draw the basic shapes

```c
clear_fig();
write_graph_config("unit_size", 30);
write_fig_config("dot_size", 3);
write_fig_config("border_color", named_color("black"));
write_fig_config("fill_color", named_color("lightGray"));
axis();
rect(-5, 3, 3, 2);          // centre, width, height
rect(4, 3, 3, 2, PI / 6);   // ... plus slope
circle(-5, -3, 1.2);        // centre, radius
ellipse(1, -3, 2, 0.8);     // centre, long radius, short radius
line(-1, 3, -1, 5);
polyline(-1, 0, 1, 1, 3, 0);
polygon(4, -4, 6, -3, 5, -1, 3, -2);
draw_dot(0, -4);
```

`polygon` closes and fills; `polyline` stays open. Both take a flat list of `x, y` pairs. `draw_dot`
draws a **square** marker whose side is `dot_size` and whose colour is `border_color`.

### Give each object its own style

The style is copied into an object when it is drawn, so write the style, then draw:

```c
clear_fig();
axis();
var names = array(6, "red", "orange", "yellow", "green", "blue", "purple");
var i;
for ( i = 0; i < 6; i++ ) {
    write_fig_config("fill_color", named_color(names[i]));
    rect(-6 + i * 2.2, 2, 2, 1);
}
write_fig_config("border_color", named_color("black"));
write_fig_config("dot_size", 6);
for ( i = 0; i < 6; i++ ) {
    draw_dot(-6 + i * 2.2, -1);
}
```

A transparent colour switches a part off: `border_color = transparent` draws fill only,
`fill_color = transparent` draws the outline only.

### Add text

```c
clear_fig();
write_graph_config("unit_size", 30);
axis();
write_fig_config("font_name", "Consolas");
write_fig_config("font_size", 16);
write_fig_config("font_color", named_color("darkRed"));
draw_text("pixel-sized text", -6, 3, PI / 6, 0.8);
draw_pinned_text("script-sized text", 2, -3, 0, 1);
```

Both take a script position, a rotation in radians and a scale factor, but they treat the graph
transform differently: `draw_text` keeps its **pixel** size and is not deformed by the transform —
only the anchor point follows the figure — while `draw_pinned_text` is laid out in script
coordinates, so a `rect` or `affine` transform scales and rotates it together with the rest of the
figure. Changing `unit_size` alone leaves both at the same pixel size; the unit cancels out. The
same distinction applies to `draw_image` and `draw_pinned_image`.

### Put arrowheads on a line

```c
clear_fig();
axis();
write_fig_config("dot_size", 2);
write_fig_config("border_color", named_color("darkGreen"));
write_fig_config("end_arrow_type", "triangle");
write_fig_config("end_arrow_size", 12);
line(-4, 0, 4, 0);
write_fig_config("end_arrow_type", "none");
write_fig_config("start_arrow_type", "triangle");
write_fig_config("start_arrow_size", 12);
line(0, -3, 0, 3);
```

Arrowheads belong to `line` and `polyline` only. The size and angle read back as `0` while the type
is `none`, so always set the type first (or read the type before trusting the other two keys).

### Plot a function

```c
clear_fig();
axis();
mysin(x) { return 2 * sin(x); }
write_fig_config("border_color", named_color("red"));
plot_function(-6, 6, "mysin");
write_fig_config("border_color", named_color("blue"));
plot_function(-6, 6, "linear", 0.5, -1);
```

The function is named by a **string**. A user function is defined like any other function and must
appear before the plot call. Arguments after the name are passed to the plotted function, so
`"linear", 0.5, -1` plots `0.5x - 1`.

### Plot polar and parametric curves

```c
clear_fig();
axis();
rose(t) { return 2 + 2 * cos(2 * t); }
write_fig_config("border_color", named_color("magenta"));
plot_polar(0, 2 * PI, "rose");
write_fig_config("border_color", named_color("darkCyan"));
plot_parametric(0, 2 * PI, "parm_lissajous", 3, 2, 3, 2);
```

A polar function maps an angle to a radius. A parametric function returns `{ x, y }`; the built-in
`parm_*` families already have that shape, and `parm_butterfly` needs no extra arguments.

### Plot an implicit equation

```c
clear_fig();
axis();
circle2(x, y)
{
    return x * x + y * y - 4;
}
write_fig_config("border_color", named_color("red"));
plot_equation(-3, 3, -3, 3, "circle2");
```

`plot_equation(x1, x2, y1, y2, func)` draws the set of points where `func(x, y) == 0` inside the
given rectangle. The function must take the two coordinates as its first two parameters.

### Plot measured data

```c
clear_fig();
axis();
var i, xary, yary;
for ( i = 0; i < 40; i++ ) {
    xary[i] = -6 + i * 0.3;
    if ( i >= 15 && i <= 24 ) {
        yary[i] = 0 / 0;                 // a gap in the data
    } else {
        yary[i] = 2 * sin(xary[i]);
    }
}
write_fig_config("border_color", named_color("darkGreen"));
plot_stream(xary, yary);                 // breaks the line at NaN
save_numerical_csv("zz_data.csv", xary);
var back = load_numerical_csv("zz_data.csv");
write_fig_config("border_color", named_color("red"));
plot_dots(back, yary);
```

`0 / 0` is NaN. `plot_line` draws one polyline and connects straight across an invalid sample;
`plot_stream` splits the line there, so the gap stays empty. The CSV helpers write and read next to
the script.

### Transform a polygon with a matrix

```c
clear_fig();
axis();
var theta = PI / 6;
var M = mat_dot(matrix(2, 2, cos(theta), -sin(theta), sin(theta), cos(theta)),
                matrix(2, 2, 1.5, 0, 0, 1.5));
var square = matrix(4, 2, -1, -1, 1, -1, 1, 1, -1, 1);
write_fig_config("fill_color", named_color("lightGray"));
polygon_mat(square);
write_fig_config("fill_color", named_color("orange"));
polygon_mat(mat_dot(square, M));
```

`matrix(rows, cols, ...)` fills row by row. `polygon_mat` accepts either a two-column matrix or two
coordinate arrays.

### Draw a recursive fractal

```c
clear_fig();
write_graph_config("unit_size", 30);
axis();
koch(x1, y1, x2, y2, depth)
{
    if ( depth == 0 ) {
        line(x1, y1, x2, y2);
        return 0;
    }
    var dx = (x2 - x1) / 3, dy = (y2 - y1) / 3;
    var ax = x1 + dx, ay = y1 + dy;
    var bx = x1 + 2 * dx, by = y1 + 2 * dy;
    var cx = (ax + bx) / 2 - 0.8660254 * dy;
    var cy = (ay + by) / 2 + 0.8660254 * dx;
    koch(x1, y1, ax, ay, depth - 1);
    koch(ax, ay, cx, cy, depth - 1);
    koch(cx, cy, bx, by, depth - 1);
    koch(bx, by, x2, y2, depth - 1);
    return 0;
}
write_fig_config("border_color", named_color("darkBlue"));
koch(-6, -3, 6, -3, 3);
koch(6, -3, 0, 7, 3);
koch(0, 7, -6, -3, 3);
```

Recursion works because the function name is already registered when the recursive calls run. A
function without `return` returns the value of its last statement; `return 0;` here just makes the
intent explicit.

### Place an image

```c
clear_fig();
axis();
var img = load_image("../FigureItNow7/icons/main-thumb.png");
draw_image(img, -4, 1, 0, 0.25, 0.25);
draw_pinned_image(img, 3, -2, PI / 6, 0.25, 0.25);
```

The path is relative to the script file. `load_image` returns an image value; draw it as often as
you like. `draw_image` keeps the raster at its pixel size and follows only the anchor point;
`draw_pinned_image` is transformed with the figure, so a `rect`/`affine` zoom or rotation resizes
and rotates it too.

### Draw in 3D

```c
clear_fig();
axis();
write_fig_config("border_color", named_color("darkGreen"));
line3d(0, 0, 0, 2, 0, 0);
line3d(0, 0, 0, 0, 2, 0);
line3d(0, 0, 0, 0, 0, 2);
var t;
for ( t = 0; t <= 4 * PI; t = t + 0.2 ) {
    line3d(cos(t) * 1.5 - 3, sin(t) * 1.5, t * 0.25,
           cos(t + 0.2) * 1.5 - 3, sin(t + 0.2) * 1.5, (t + 0.2) * 0.25);
}
```

The z axis is projected onto the pixel plane using `axis_rad_z` and `axis_scale_z` (defaults: lower
left, `0.618` of an x/y unit). Change them to change the viewing direction of every `line3d`.

### Transform the whole figure

```c
clear_fig();
axis();
write_graph_config("transform", "affine");
write_graph_config("affine_trans_append_rotate", PI / 6);
write_graph_config("affine_trans_append_scale", array(2, 1.5, 1.5));
write_graph_config("affine_trans_append_translate", array(2, 1, -1));
write_fig_config("fill_color", named_color("orange"));
rect(0, 0, 4, 2);
```

The transform applies to the axes and labels too — the whole drawing is deformed, not the camera.
`write_graph_config("transform", "rect")` plus `rect_trans_zoom_x/y` is the simpler per-axis zoom.

## Gotchas

* **Draw keeps the old figure.** The editor's figure container is not emptied between runs, and
  objects are only removed by `clear_fig()`. Start every script with it.
* **Style is captured at drawing time.** Writing a style after a shape does not restyle that shape.
  This is what makes the per-object colour loops work.
* **Function names in plots are strings.** A typo (`"mysin "`, wrong case) turns into
  `Execute function failed.`, not an empty curve.
* **Sampling is finite.** The plotters sample a fixed number of points; a curve with very fast
  oscillations needs a narrower range to look smooth. Function plotters skip a sample that evaluates
  to NaN/inf; `plot_stream` breaks the line there, while `plot_line` jumps straight across.
* **Coordinates are not clipped.** There is no automatic fit-to-panel; a shape outside the visible
  range simply does not appear.
* **`print` writes to stderr.** When capturing console output, redirect `2>` as well as `1>`.
* **Extra arguments are allowed.** `draw_dot(1, 2, 3)` draws the dot and ignores the third value;
  missing required arguments are an error.

## See also

* [Figure and Graph Configuration](Configuration-Files) — every key used above
* [Built-in Functions](Builtin-Functions) — full prototypes of the drawing, plotting and matrix functions
* [Language: Arrays and Matrices](Language-Arrays-and-Matrices) — the array/matrix semantics behind the data recipes
* [Language: Functions](Language-Functions) — user functions, recursion and extra arguments
* [Command Line](Command-Line) — batch rendering options
* [Getting Started](Getting-Started) — install, build and export
