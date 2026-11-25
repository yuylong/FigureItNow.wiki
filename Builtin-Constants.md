# Built-in Constants

FigureItNow installs a set of system variables into the root environment at start-up. They are available to every script, in every function, without a `var` declaration, and they are **write protected**: assigning to one of them is rejected at run time with `Invalid expression.`.

This page is generated from `finExecVariableSysvar.cpp`, which is the single source of truth for the 52 numeric constants, `NIL` and the 4 application strings below.

## Basic constants

| Constant | Value | Description |
| --- | --- | --- |
| `PI` | 3.141592653589793 | π, the ratio of a circle's circumference to its diameter. |
| `E` | 2.718281828459045 | e, Euler's number, the base of the natural logarithm. |

## Unit prefixes

Multiplying by these keeps the arithmetic readable:

```c
var bandwidth = 4.5 * MILLION;   // 4500000
var duty      = 25 * PERCENT;    // 0.25
```

| Constant | Value | Description |
| --- | --- | --- |
| `KILO` | 1000 | Unit prefix, 10³. |
| `MILLION` | 1000000 | Unit prefix, 10⁶. |
| `BILLION` | 1000000000 | Unit prefix, 10⁹. |
| `TRILLION` | 1000000000000 | Unit prefix, 10¹². |
| `QUARTER` | 0.25 | 1/4. |
| `PERCENT` | 0.01 | 1/100. |
| `PERMILLE` | 0.001 | 1/1000. |
| `PPM` | 1e-06 | Parts per million, 10⁻⁶. |
| `PPB` | 1e-09 | Parts per billion, 10⁻⁹. |

## Mathematical constants

Forty-one named constants, mostly limits and constants from number theory. Values are shown with the shortest decimal form that round-trips to the same 64-bit `double`.

| Constant | Value | Description |
| --- | --- | --- |
| `PYTHAGORAS_CONST` | 1.4142135623730951 | Pythagoras' constant, √2. |
| `THEODORUS_CONST` | 1.7320508075688772 | Theodorus' constant, √3. |
| `EULER_MASCHERONI_CONST` | 0.5772156649015329 | Euler–Mascheroni constant γ. |
| `GOLDEN_RATIO` | 1.618033988749895 | Golden ratio φ. |
| `MEISSEL_MERTENS_CONST` | 0.26149721284764277 | Meissel–Mertens constant. |
| `BERNSTEINS_CONST` | 0.2801694990238691 | Bernstein's constant. |
| `GAUSS_KUZMIN_WIRSING_CONST` | 0.30366300289873266 | Gauss–Kuzmin–Wirsing constant. |
| `HAFNER_SARNAK_MCCURLEY_CONST` | 0.353236371854996 | Hafner–Sarnak–McCurley constant. |
| `LANDAUS_CONST` | 0.5 | Landau's constant. |
| `OMEGA_CONST` | 0.5671432904097838 | Omega constant, the solution of x·eˣ = 1. |
| `GOLOMB_DICKMAN_CONST` | 0.6243299885435508 | Golomb–Dickman constant. |
| `CAHENS_CONST` | 0.6434105462 | Cahen's constant. |
| `TWIN_PRIME_CONST` | 0.6601618158468696 | Twin prime constant. |
| `LAPLACE_LIMIT` | 0.6627434193491816 | Laplace limit. |
| `EMBREE_TREFETHEN_CONST` | 0.70258 | Embree–Trefethen constant. |
| `LANDAU_RAMANUJAN_CONST` | 0.7642236535892206 | Landau–Ramanujan constant. |
| `ALLADI_GRINSTEAD_CONST` | 0.8093940205 | Alladi–Grinstead constant. |
| `PRIME_QUAD_BRUNS_CONST` | 0.87058838 | Brun's constant for prime quadruplets. |
| `CATALANS_CONST` | 0.915965594177219 | Catalan's constant. |
| `LEGENDRES_CONST` | 1 | Legendre's constant. |
| `LENGYELS_CONST` | 1.0986858055 | Lengyel's constant. |
| `VISWANATHS_CONST` | 1.13198824 | Viswanath's constant. |
| `APERYS_CONST` | 1.2020569031595942 | Apéry's constant, ζ(3). |
| `CONWAYS_CONST` | 1.3035772690342964 | Conway's constant. |
| `MILLS_CONST` | 1.3063778838630806 | Mills' constant. |
| `PLASTIC_CONST` | 1.324717957244746 | Plastic number, the real root of x³ = x + 1. |
| `RAMANUJAN_SOLDNER_CONST` | 1.451369234883381 | Ramanujan–Soldner constant. |
| `BACKHOUSES_CONST` | 1.4560749485826896 | Backhouse's constant. |
| `PORTERS_CONST` | 1.4670780794 | Porter's constant. |
| `LIEBS_SQR_ICE_CONST` | 1.5396007178 | Lieb's square ice constant. |
| `ERDOS_BORWEIN_CONST` | 1.6066951524152917 | Erdős–Borwein constant. |
| `NIVENS_CONST` | 1.7052111401053678 | Niven's constant. |
| `TWIN_PRIMES_BRUNS_CONST` | 1.902160583104 | Brun's constant for twin primes. |
| `UNIVERSAL_PARABOLIC_CONST` | 2.295587149392638 | Universal parabolic constant. |
| `FEIGENBAUM_CONST_2ND` | 2.5029078750958926 | Second Feigenbaum constant δ. |
| `SIERPINSKIS_CONST` | 2.5849817595792532 | Sierpiński's constant. |
| `KHINCHINS_CONST` | 2.6854520010653062 | Khinchin's constant. |
| `FRANSEN_ROBINSON_CONST` | 2.8077702420285195 | Fransén–Robinson constant. |
| `LEVYS_CONST` | 3.2758229187218113 | Lévy's constant. |
| `RECIPROCAL_FIBONACCI_CONST` | 3.3598856662431777 | Reciprocal Fibonacci constant. |
| `FEIGENBAUM_CONST` | 4.66920160910299 | First Feigenbaum constant α. |

## Special value

| Constant | Value | Description |
| --- | --- | --- |
| `NIL` | — | The null value. A variable declared without an initializer starts as `NIL`. |

## Application information

Useful in a figure caption or in `print()` output:

```c
draw_text("Drawn with " + APP_NAME + " " + APP_VERSION, -7, -4, 0, 0.8);
```

| Variable | Value | Description |
| --- | --- | --- |
| `APP_NAME` | `FigureItNow` | Application name. |
| `APP_PRIME_VER` | `7` | Application major (prime) version. |
| `APP_VERSION` | *(build metadata)* | Full application version, derived from `git describe` at build time. |
| `APP_AUTHOR` | `Yulong Yu` | Application author. |

## See also

* [Built-in Functions](Builtin-Functions)
* [Script Language](Script-Language)
* [Language: Expressions and Operators](Language-Expressions-and-Operators)
* [Getting Started](Getting-Started)
