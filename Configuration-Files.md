# Figure and Graph Configuration

FIN-7 keeps **two configuration objects** in memory while a script runs, and scripts change them
with four built-in functions:

| Function | Purpose |
| --- | --- |
| `read_fig_config (cfgname)` | Read one style setting of the current figure configuration. |
| `write_fig_config (cfgname, value)` | Change one style setting. |
| `read_graph_config (cfgname)` | Read one setting of the drawing panel / coordinate system. |
| `write_graph_config (cfgname, value)` | Change one setting of the drawing panel / coordinate system. |

There is **no configuration file** to edit: no `.ini`, `.json` or `.cfg` describes a figure or a
panel. The only setting FIN-7 persists between sessions is the UI language (see the end of this
page). Everything below lives for one run and is rebuilt for the next one.

## The two objects

| Object | Controls | Read/write with |
| --- | --- | --- |
| `finFigureConfig` | Appearance of drawn objects: border pen (colour + width), fill, arrowheads at both line ends, text font/colour. | `read_fig_config` / `write_fig_config` |
| `finGraphConfig` | The drawing panel and the script→pixel mapping: panel size, background, pixel origin, unit size, 3-D z axis, optional coordinate transform, render level. | `read_graph_config` / `write_graph_config` |

Plots and primitives read the graph configuration when the figure is converted to pixels, so a
graph change applies to the whole figure, including objects drawn earlier.

## When a setting takes effect

**Figure style is copied into each object as it is drawn.** `finFigureContainer::appendFigureObject()`
copies the current `finFigureConfig` into the new object, so a later change only affects objects
created afterwards:

```c
write_fig_config("border_color", named_color("red"));
line(-2, 0, -1, 0);                       // red
write_fig_config("border_color", named_color("blue"));
line(1, 0, 2, 0);                         // blue
```

This "set the style, then draw" order is how one script draws a multi-coloured figure.

**`clear_fig()` does not reset the configuration.** It deletes the figure objects only; the current
style and panel settings survive, so a script can be re-run after `clear_fig()` with its previous
colours still in force.

**Where the starting values come from:**

| Mode | Starting `finFigureConfig` / `finGraphConfig` |
| --- | --- |
| GUI | `MainWindow` copies the values of the *Figure Configuration* and *Graph Configuration* dialogs into the editor **before every Draw**. A `clear_fig()`-less re-run therefore starts from the dialog values, not from the previous run's final state. |
| Console (`-c`) | Built-in defaults. Every input file gets a fresh `finFigureContainer`, so no value leaks from one file to the next. |

See [GUI Guide](GUI-Guide) for the dialogs themselves.

## Reading and writing keys

* **Key names are case-sensitive.** `"dot_size"` works, `"DOT_SIZE"` fails.
* **A read returns a write-protected value.** `read_fig_config("dot_size") = 5;` is rejected as
  `Invalid expression.`
* **An unknown key, or a value of the wrong type, aborts the script.** The diagnostic is the generic
  `Execute function failed.`; nothing is drawn from that point on.
* **Writes take effect immediately** and are visible to the next `read_*_config` call.
* `read_*_config` for a colour and for a 2-D point/size returns an **array**, not a string.

## Value formats

| Value kind | Script form | Notes |
| --- | --- | --- |
| number | `40`, `0.5`, `-2 * PI` | Stored as a double. |
| string | `"triangle"` | Double quotes; escapes as in the rest of the language. |
| colour | `named_color("steelBlue")`, or `array(3, r, g, b)` / `array(4, r, g, b, a)` | Channels are **0 … 1** and are clamped. Three channels imply `a = 1`. A read always returns `{ r, g, b, a }`. |
| boolean | `1` / `0`, `"yes"` / `"true"` | A number is false only when it is within ±1e-8 of zero; a string is true only when it is `yes` or `true` (case-insensitive). A read returns `0` or `1`. |
| point / size | `array(2, x, y)` | `array(n, ...)` takes the element count first: `array(2, 800, 600)` is `{ 800, 600 }`. |

Colours round-trip through 8 bits per channel: writing `0.5` and reading it back yields about
`0.500008`. Compare colours with a tolerance if you test them in a script.

A colour that is not a numeric array (for example `"red"` instead of `named_color("red")`) is
rejected with `EC_INVALID_PARAM` — see [Rejected values](#values-that-are-rejected).

## Figure keys

Defaults are those of a fresh container (the GUI dialog may change them before the run).

| Key | Value | Default | Meaning |
| --- | --- | --- | --- |
| `dot_size` | number | `1` | Width of the border pen in pixels. It is the line thickness, the side of a `draw_dot()` marker, and the stroke width of arrowheads. Fractional values round-trip unchanged (`write_fig_config("dot_size", 0.4)` reads back as `0.4`). A `draw_dot()` marker is drawn at least one pixel wide so it stays visible. |
| `border_color` | colour | black `{0,0,0,1}` | Border/stroke colour, and the fill colour of `draw_dot()` markers. |
| `fill_color` | colour | transparent `{0,0,0,0}` | Fill of closed shapes (`rect`, `circle`, `ellipse`, `polygon`, …). Transparent means "outline only". |
| `start_arrow_type` | string | `none` | `none` or `triangle`; any other text (including `TRIANGLE`) silently becomes `none`. |
| `start_arrow_size` | number | `12` when enabled; reads as `0` while the type is `none` | Arrowhead length in pixels. |
| `start_arrow_rad` | number | `PI / 4` when enabled; reads as `0` while the type is `none` | Arrowhead opening angle in radians. The stored value is folded into `[0, PI)`. |
| `end_arrow_type` | string | `none` | Same as `start_arrow_type`, for the end of a line. |
| `end_arrow_size` | number | `12` when enabled; reads as `0` while `none` | Arrowhead length in pixels. |
| `end_arrow_rad` | number | `PI / 4` when enabled; reads as `0` while `none` | Opening angle in radians, folded into `[0, PI)`. |
| `font_name` | string | `Arial` | Font family of `draw_text`, `draw_pinned_text` and axis labels. |
| `font_size` | number | `12` | Point size. A value ≤ 0 is rejected by Qt with a warning and the previous size is kept. |
| `font_bold` | boolean | `0` | Bold text. |
| `font_italic` | boolean | `0` | Italic text. |
| `font_color` | colour | black `{0,0,0,1}` | Glyph colour of all text, including axis ticks and titles. |

Arrowheads are drawn on `line()` and `polyline()` only. `plot_*` curves explicitly disable them,
and `draw_dot()`, `rect()`, `circle()`, `ellipse()` and `polygon()` ignore them.

## Graph keys

| Key | Value | Default | Meaning |
| --- | --- | --- | --- |
| `unit_size` | number | `40` | Pixels per script unit on both axes. |
| `background_color` | colour | white `{1,1,1,1}` | Panel background, also used by exports. |
| `panel_width` | number | `640` | Panel width in pixels. |
| `panel_height` | number | `480` | Panel height in pixels. |
| `panel_size` | 2 numbers | `{640, 480}` | Width and height together. Writing an array shorter than 2 elements uses `0` for the missing one. |
| `origin_point_x` | number | `320` | Pixel column of the script origin. |
| `origin_point_y` | number | `240` | Pixel row of the script origin. |
| `origin_point` | 2 numbers | `{320, 240}` | Both coordinates together. |
| `axis_rad_z` | number | `-3 * PI / 4` (`-2.35619`) | Direction of the z axis in the pixel plane (radians). |
| `axis_scale_z` | number | `0.618` | Length of one z unit relative to one x/y unit. |
| `render_level` | string | `high_antialiasing` | See [Render levels](#render-levels). |
| `transform` | string | `none` | `none`, `rect` or `affine`, case-insensitive. Unknown text becomes `none`. |
| `rect_trans_zoom_x` | number | `1` | Per-axis zoom; only valid while `transform` is `rect`. |
| `rect_trans_zoom_y` | number | `1` | Per-axis zoom; only valid while `transform` is `rect`. |
| `affine_trans_act_cnt` | number (read-only) | `0` | Number of recorded affine actions. |
| `affine_trans_append_rotate` | number | – | Append a rotation by the given radians. Only valid while `transform` is `affine`. |
| `affine_trans_append_scale` | 2 numbers | – | Append a scale by `{ sx, sy }`. Only valid while `transform` is `affine`. |
| `affine_trans_append_translate` | 2 numbers | – | Append a translation by `{ tx, ty }`. Only valid while `transform` is `affine`. |
| `affine_trans_clear_act` | any | – | Write-only: discard all recorded actions. The call still needs a second argument, e.g. `write_graph_config("affine_trans_clear_act", 0);`. |
| `affine_trans_act_type` | read-only | – | Intended to return the action names; currently aborts the process (see below). |
| `affine_trans_act_arg` | read-only | – | Intended to return the action arguments; currently aborts the process (see below). |

Using a `rect_trans_*` key while `transform` is not `rect`, or an `affine_trans_*` key while it is
not `affine`, reports `Execute function failed.` and stops the script.

## Coordinate mapping

Script coordinates are converted to panel pixels in this order:

1. the optional `transform` is applied (still in script units);
2. the y coordinate is negated, because script y points **up** while pixel y points **down**;
3. the result is multiplied by `unit_size` and shifted by `origin_point`.

With the defaults, script `(0, 0)` is pixel `(320, 240)`, script `(1, 0)` is one `unit_size` to the
right, and `(0, 1)` is one `unit_size` **up**. The visible script range is therefore

```text
x: -origin_point_x / unit_size  …  (panel_width  - origin_point_x) / unit_size
y: -origin_point_y / unit_size  …  (panel_height - origin_point_y) / unit_size
```

so the defaults show roughly `x ∈ [-8, 8]` and `y ∈ [-6, 6]`. A shape whose coordinates fall
outside that rectangle is simply not visible; nothing clips it into view automatically.

`axis()` draws the two axes in figure style, with ticks and labels at automatic steps, across the
whole panel.

## Transforms

`transform` deforms the whole figure before it is converted to pixels. It is applied to axes, ticks,
labels, images and 3-D projections as well, so a transformed figure looks like a distorted drawing,
not a rotated camera.

| `transform` | Effect | Keys |
| --- | --- | --- |
| `none` | Identity. | – |
| `rect` | Independent zoom of the two axes, no rotation or translation. | `rect_trans_zoom_x`, `rect_trans_zoom_y` (both must be > 0) |
| `affine` | An ordered list of rotations, scales and translations, merged into one matrix. | `affine_trans_append_*`, `affine_trans_clear_act`, `affine_trans_act_cnt` |

```c
write_graph_config("transform", "affine");
write_graph_config("affine_trans_append_rotate", PI / 6);          // rotate 30°
write_graph_config("affine_trans_append_scale", array(2, 1.5, 1.5)); // then scale
write_graph_config("affine_trans_append_translate", array(2, 1, -1)); // then shift
```

Actions are applied in the order they are appended. Changing `transform` to a **different** type
replaces the transform object, so its parameters are lost: switching `rect` → `none` → `rect` leaves
both zoom factors at `1` again. Re-writing the type that is already installed is a no-op, so it is
harmless to assert `transform` before setting the parameters. Build the transform once per run,
before drawing.

## Render levels

| `render_level` | Painter hints |
| --- | --- |
| `high_antialiasing` | Antialiasing + smooth pixmap transform (default) |
| `antialiasing` | Antialiasing only |
| `smooth_image` | Smooth pixmap transform only |
| `none` | *Currently also Antialiasing (see below.)* |

Unknown text falls back to `antialiasing` silently. Because `none` is parsed to the same hints,
this version has no way to switch antialiasing fully off.

## A complete canvas setup

```c
clear_fig();
write_graph_config("panel_size", array(2, 800, 600));
write_graph_config("origin_point", array(2, 400, 300));
write_graph_config("unit_size", 50);
write_graph_config("background_color", named_color("lightGray"));
axis();
write_fig_config("border_color", named_color("navy"));
write_fig_config("dot_size", 2);
circle(0, 0, 2);
```

Panel `800 × 600`, origin in the centre, 50 pixels per unit → the visible range is
`x ∈ [-8, 8]`, `y ∈ [-6, 6]`.

## Known limitations

These are behaviours of the current implementation, documented so a script does not rely on them
by accident.

* **`start_arrow_rad` changes the end arrow.** `finFigureConfig::setStartArrowRadian()` forwards
  the value to `_endArrow`, so the start arrowhead keeps its default `PI / 4` opening angle. Set
  `end_arrow_rad` last if you need a specific end angle; the start angle cannot be changed.
* **Reading the affine action list aborts the process.** `read_graph_config("affine_trans_act_type")`
  and `read_graph_config("affine_trans_act_arg")` throw an internal type error
  (`Variable type is already set.`) instead of returning a value. Only `affine_trans_act_cnt` can be
  read safely.
* **Arrow size and angle read as `0` while the arrowhead is `none`.** This makes a
  write/read round-trip of the size/angle look like it was ignored.
* **`render_level = "none"` reads back as `antialiasing`.**

### Values that are rejected

`write_fig_config` and `write_graph_config` validate their input. An invalid value is reported as
`EC_INVALID_PARAM` (a critical-level log line) and **stops the current script**; the process keeps
running, so the remaining files in a console batch are still processed:

| Call | Trigger | Message |
| --- | --- | --- |
| `write_fig_config("dot_size", v)` | `v <= 0` | `Dot size must be positive.` |
| `write_fig_config("*_arrow_size", v)` | `v < 0` | `Arrow length cannot be negative.` |
| `write_fig_config("*_color", v)` | `v` is not a numeric array (a string such as `"red"` is rejected; use `named_color`) | `Color variable must be a numeric array.` |
| `write_graph_config("rect_trans_zoom_x/y", v)` | `v <= 0` | `Axis zoom X must be positive` |

`unit_size`, `panel_width` and `panel_height` are **not** validated: `0` or a negative value is
accepted and produces an unusable (empty or degenerate) panel rather than an error.

## The one persisted setting

The UI language is stored outside the script world, in a Qt INI file:

* Windows: `%APPDATA%\FigureItNow\FigureItNow7.ini`
* Key: `ui/language` (an empty/absent value follows the system locale)

Everything else in this page is per-run state.

## See also

* [GUI Guide](GUI-Guide) — the two configuration dialogs and the Draw button
* [Built-in Constants](Builtin-Constants) — `PI`, `E` and the named mathematical constants
* [Built-in Functions](Builtin-Functions) — `named_color`, `axis` and every drawing primitive
* [Language: Arrays and Matrices](Language-Arrays-and-Matrices) — `array()` and array indexing
* [Examples Cookbook](Examples-Cookbook) — full scripts that build on these keys
* [FAQ and Troubleshooting](FAQ-and-Troubleshooting) — what to do when a script stops
