# Basic Concepts

FigureItNow is driven by a predefined C-styled script language. If you have some basic knowledge or experience with some other advanced programming language, you can easily master this script language and create incredible script code in FigureItNow.

The FigureItNow script (_FIN-Script_) code consists of **statements**. A statement is the execution unit of the whole script program, and during the runtime, FigureItNow will execute all the statements of the given script program one by one. Some kinds of statements, such as branch statements, have sub-statements, which form recursive structures as if the recursive structure in C and other advanced programming language. We have seven types of statements defined in FigureItNow script language, which are

_**Expression Statements**_: are the statements which express the figuring actions on FigureItNow, such do the compute, execute commands, and draw figures. These statements are presented as an arithmetic express or a function invocation.

_**Variable Definitions**_: are the variable declarations and definitions leading with a keyword `var`. All the variables cannot be used until the corresponding variable definitions.

_**Function Definitions**_: declare and define functions with a keyword `func`. The same as variables, a function cannot be invoked until the corresponding function definition.

_**Branch Statements**_: control the actions of the script under different conditions. FIN-script introduces a C-like style branch statement, and uses `if`, `elif`, and `else` as the corresponding keywords.

_**Loop Statements**_: describe the statements that need to run repeatedly. Also like a C code, FIN-script provides two kinds of loop statements, i.e. `for` statement and `while` statement.

_**Labels**_: give a mark on the code, and have no effect on figuring. The label can be used as a destination of `goto` statements.

_**Flow Control Statements**_: change the execution order of the code, such as `goto` statement to jump to a certain destination, `break` statement to jump out the current loop, `continue` statement to jump to the next loop step, and `return` statement to jump out the current function, and so on.

## An example

We start our description from a vivid example. Below is a FIN-script example to draw a parabola.

```C
func myParabola (x, a, b, c) {
    return (a * x ^ 2 + b * x + c);
}
var cnstA = 0.5, cnstB = 0, cnstC = -1;
axis ();
plot_function (-10, 10, "myParabola", cnstA, cnstB, cnstC);
```

This example consists four statements. The first statement defines a function of to compute quadratic polynomial with given variable and parameters. The second statement defines three variables, and gives their initial values. The third and forth statements are expression statements to describe figuring actions, which draw a 2D axis and a parabola according to the quadratic polynomial and parameters we defined in the first and second statements.

FigureItNow executes of the script along with its statements in order. In this example, for the first two statements, FigureItNow records the functions and variables in the memory for further invocation. And for the last two statements, FigureItNow takes the certain actions according the expressions and the function implements.

In the rest of this document, the detailed information of each elements in the FIN-script will be explained. We will start from the variable and expression, and then we come to the branch, loop and flow control. Base on those knowledge about the structural programming with FIN-script, we will investigate the topic on function. We will show you how to build up your own functions to construct a beautiful code, and introduce every internal functions with native implementations in FigureItNow.

# Variable and Expression

This section gives a definitive guide to variable and expression, which form both the foundation of FIN-script.

## Variable and immediate data

Five data types are employed in FIN-script, which are

* _**Null**_ is default value of variable without an initialization. No immediate data form is available in FIN-script.

* _**Numerical Value**_ represents a real number. The immediate data can be written in a form of an integer (_such as `1`, `200`, and `-55`_), a decimal fraction (_such as `1.2` and `0.3`_), or a scientific notation (_suach as `3.14e+3` and `6.28e-2`_). FIN-script uses 64-bit double-precised float number to store a numerical value.

* _**String**_ represents a text of characters. The immediate data is wrapped in a pair of double quotation marks, such as `"hello world!"` and `"Figure 1"`.

* _**Image**_ represents a pixel-mapped image loaded from an image file. No immediate data form is available in FIN-script, but you can load an image use internal function `load_image` (which will be introduced later).

* _**Array**_ aggregates multiple variables into one. Many complex data structure is represented in FIN-script using an array variable, such as a vector (a one-dimension array of numerical values), a matrix (an array of arrays of numerical values with a same size), a color (an array of three or four numerical values), and so on. No immediate data form is available in FIN-script, but you can construct an array with some internal function such as `array`, `matrix`, `color`, and so on.

In addition to immediate data, you can declare and define as many variable as you need in your own script code. The keyword `var` is used to declare a variable. Three possible forms can be used in FIN-script. Note that, all the variables must be read or written after their declaration.

```C
var a;
var b = 0;
var c = 3.14, d = "hello world", e = (c + 1) * 2;
```
FigureItNow installs some frequently used constants which can be used directly without declaration, such as PI and e. A detailed list of internal constants is given in a separate section later in this document.

## Expression

An expression is an immediate data, a variable, a mathematical formula, a function invocation, or a combination of the former, which represents the computation, operation or command in FIN-script. Some examples are given below.

```C
a + b * 2.0
answer = 3 * cos (alpha) + ln (p)
plot_function (-10, 10, "parabola", 1, 0, 0)
```

A mathematical formula connects immediate data and variables to presents a certain computation, which forms the foundation of computation in FIN-script. There are 30 operators implemented in FigureItNow, which is listed below.

| Operator | Syntax    | Description                                           |
|:--------:|:---------:|:------------------------------------------------------|
| `+`      | `E1 + E2` | Numerical addition or string concatenation            |
| `-`      | `E1 - E2` | Numerical subtraction                                 |
| `+`      | `+E1`     | Keep numerical signature                              |
| `-`      | `-E1`     | Reverse numerical signature                           |
| `*`      | `E1 * E2` | Numerical multiplication                              |
| `/`      | `E1 / E2` | Numerical division                                    |
| `%`      | `E1 % E2` | Numerical modulo operation or arithmetical compliment |

# Flow control

Flow control statements change the execution order of FIN-script. You can use these statements to run different code paths under different conditions. There are three categories in flow control statements, which are

* __Branches__ run different piece of codes under different conditions;
* __Loop__ runs a certain piece of code for multi-rounds; and
* __Go-To__ forcely changes the next executing statement.

## Branches

FIN-script employs `if`, `elif`, and `else` keywords to express the branches, whose syntax format is defined as following.

```C
if ( condition1 ) {
    statements1;
} elif ( condition2 ) {
    statements2;
} else {
    statements3;
}
```

# Function

Function (_also referred as Sub-program_) is a program blocks that performs a certain functionality. Two kinds of functions are support, which are

* __Internal predefined functions__, the functions can be used directly without any declaration; and
* __User-defined functions__, the functions defined in FIN-script code by the coder.

## Function invocation

A function contains four elements in FIN-Script language, which are function name, arguments, function body, and returning value. The function name identifies a certain function, and the function body defines the processing details from the arguments to the returning value.

Like other computer languages, you need to invoke a function to make it works. Both internal functions and user-defined functions share the same way of invocation, which syntax is `function_name (arg1, arg2, ...)`. Below are some examples.

```C
axis ();
plot_parametric (-6 * PI,6 * PI,"parm_butterfly");
wave = sin (x) + 1;
```

## Function definition

FIN-script allows user to define their own specific functions in script codes. Each user-defined function must be defined before their invocations.

# Internal Constants and Functions

FIN-script introduce many internal constants and functions to support the basic requirement to draw mathematical figures.

## Internal constants

| Constant | Value           | Description                                          |
|:--------:|:---------------:|:-----------------------------------------------------|
| `E`      | Approx. 2.71828 | Euler's number (Napier's constant)                   |
| `PI`     | Approx. 3.14159 | The ratio of a circle's circumference to its diamete |

## Internal functions

### Figuring functions

| Prototype               | Description                               |
|:------------------------|:------------------------------------------|
| `draw_dot (cx, cy)`     | Draw a dot at position (cx, cy)           |
| `line (x1, y1, x2, y2)` | Draw a line between (x1, y1) and (x2, y2) |

### Plotting functions

### Configuration functions

### mathematical computation

### Matrix computation

### String functions

### Image processing
