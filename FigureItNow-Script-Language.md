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
var cnstA = 0.5, cnstB = 0, cnstC = -1
axis ();
plot_function (-10, 10, "myParabola", cnstA, cnstB, cnstC);
```

This example consists four statements. The first statement defines a function of to compute quadratic polynomial with given variable and parameters. The second statement defines three variables, and gives their initial values. The third and forth statements are expression statements to describe figuring actions, which draw a 2D axis and a parabola according to the quadratic polynomial and parameters we defined in the first and second statements.

FigureItNow executes of the script along with its statements in order. In this example, for the first two statements, FigureItNow records the functions and variables in the memory for further invocation. And for the last two statements, FigureItNow takes the certain actions according the expressions and the function implements.

In the rest of this document, the detailed information of each elements in the FIN-script will be explained. We will start from the variable and expression, and then we comes to the branch, loop and flow control. Base on those knowledge about the structural programming with FIN-script, we will investigate the topic on function. We will show you how to build up your own functions to construct a beautiful code, and introduce every internal functions with native implementations in FigureItNow.