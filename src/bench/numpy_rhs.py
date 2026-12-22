"""A BioNetGen network's ODE right-hand side in NumPy, written from its ``.net``.

This is what a Python user without BNGsim would hand SciPy: a function
``f(t, y)`` that computes the rates as arrays and multiplies them by a
stoichiometry matrix. The harness builds it from the text of the ``.net`` that
BNG2.pl wrote, with no BNGsim code anywhere in it, so a trajectory SciPy
integrates from it (the ``scipy-net`` sweep, ``capabilities/scipy_ode.py``) is an
independent check of BNGsim's reading of the network as well as of its solver.

**What it computes.** A reaction's rate is its rate expression times the amount of
each reactant, a repeated reactant twice (BioNetGen's mass action for ODEs); a
``$``-fixed species never changes. A rate expression that reads no observable, no
function of one and no time is a number, evaluated once. The others are compiled
into one Python function of the time and the observables, called once per
evaluation, in which each function a rate needs is computed once.

**Parameters** are numbers in what is written, unless the caller names some to
``vary`` (the scan sweeps, ``capabilities/pair_scan.py``). Those are inputs:
``NumpyRHS.set_parameters`` takes their values and computes, once per set, everything
that depends on them and not on the state (derived parameters, functions of
parameters, constant rates, initial amounts), and the compiled function reads the
results. Nothing is read or compiled again.

**Expressions** are read by a small parser of its own (``_Parser``) that accepts
only numbers, names the network defines, ``time()``, ``+ - * / ^``, comparisons,
``&&``, ``||``, ``if`` and BNGL's functions (``FUNCTIONS``). It writes each name as an
identifier of its own, so no text of a model file is ever run. Arithmetic follows C, as
every other engine's does: a division by zero is an infinity or a NaN, not an
exception. The compiled function is plain Python arithmetic, as a user would write it;
where that raises, the same expressions are computed again in C's arithmetic
(``_CDivision``).

**What it refuses** (:class:`Unsupported`, with the reason): the ``Sat``, ``MM``,
``Hill``, ``Arrhenius`` and ``FunctionProduct`` rate laws, local functions, table
functions, ``mratio``, and any function or name it does not know. Such a model is
recorded as not applicable to the sweep, never as a failure of SciPy.

``bench.netfile`` reads the same files for the harness's own checks, and evaluates
their expressions one at a time; this module shares its block reader and none of
its evaluation, which has to be fast here.
"""

from __future__ import annotations

import ast
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from .netfile import NetFileError, _blocks, _fixed_name, _indices

# What the right-hand side computes and how, in every definition that times it: a
# change that alters its values or its cost restales the results.
VERSION = "1"
# Up to this many species x reactions the stoichiometry is a dense array, whose
# product costs less than a sparse one's fixed overhead; above it, SciPy's CSR. (On
# corpus networks the two cost the same between 10,000 and 19,000.)
DENSE_CELLS = 10_000


class Unsupported(ValueError):
    """A ``.net`` this module does not write a right-hand side for, and why."""


# --------------------------------------------------------------------------- #
# Arithmetic
# --------------------------------------------------------------------------- #
def _pow(a: float, b: float) -> float:
    try:
        return math.pow(a, b)
    except OverflowError:
        return -math.inf if a < 0 and b % 2 == 1 else math.inf
    except ValueError:
        # 0 to a negative power is an infinity; a negative number to a power that is
        # not whole is not a number.
        if a == 0:
            return math.copysign(math.inf, a) if b % 2 == 1 else math.inf
        return math.nan


def _div(a: float, b: float) -> float:
    try:
        return a / b
    except ZeroDivisionError:
        if a == 0 or math.isnan(a):
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _log_of(log):
    def fn(x: float) -> float:
        try:
            return log(x)
        except ValueError:
            return -math.inf if x == 0 else math.nan
    return fn


def _or(value: float, fn):
    """``fn``, with ``value`` where it raises: outside its domain, or too large."""
    def safe(x: float) -> float:
        try:
            return fn(x)
        except (ValueError, OverflowError):
            return value
    return safe


def _sinh(x: float) -> float:
    try:
        return math.sinh(x)
    except OverflowError:
        return math.copysign(math.inf, x)


def _atanh(x: float) -> float:
    try:
        return math.atanh(x)
    except ValueError:
        return math.copysign(math.inf, x) if abs(x) == 1 else math.nan


def _rint(x: float) -> float:
    """BNGL's ``rint``: the nearest whole number, a half rounded up."""
    return float(math.floor(x + 0.5)) if math.isfinite(x) else x


def _sum(*values: float) -> float:
    return sum(values)


def _average(*values: float) -> float:
    return sum(values) / len(values)


# BNGL's functions (BioNetGen's Perl2/Expression.pm): (number of arguments, or None for
# one or more; the fast form, which may raise where C would give an infinity or a NaN;
# the form that gives it).
FUNCTIONS: dict[str, tuple[int | None, Any, Any]] = {
    "exp": (1, math.exp, _or(math.inf, math.exp)),
    "ln": (1, math.log, _log_of(math.log)),
    "log2": (1, math.log2, _log_of(math.log2)),
    "log10": (1, math.log10, _log_of(math.log10)),
    "sqrt": (1, math.sqrt, _or(math.nan, math.sqrt)),
    "abs": (1, abs, abs),
    "rint": (1, _rint, _rint),
    "sin": (1, math.sin, _or(math.nan, math.sin)),
    "cos": (1, math.cos, _or(math.nan, math.cos)),
    "tan": (1, math.tan, _or(math.nan, math.tan)),
    "asin": (1, math.asin, _or(math.nan, math.asin)),
    "acos": (1, math.acos, _or(math.nan, math.acos)),
    "atan": (1, math.atan, math.atan),
    "sinh": (1, math.sinh, _sinh),
    "cosh": (1, math.cosh, _or(math.inf, math.cosh)),
    "tanh": (1, math.tanh, math.tanh),
    "asinh": (1, math.asinh, math.asinh),
    "acosh": (1, math.acosh, _or(math.nan, math.acosh)),
    "atanh": (1, math.atanh, _atanh),
    "min": (None, min, min),
    "max": (None, max, max),
    "sum": (None, _sum, _sum),
    "avg": (None, _average, _average),
}
CONSTANTS = {"_pi": math.pi, "_e": math.e}

# The names compiled code can see: these functions and nothing else (no builtins).
_VALUES = {"__builtins__": {}, "_inf": math.inf, "_nan": math.nan}
_FAST = {**_VALUES, "_pow": math.pow,
         **{f"_f_{n}": fast for n, (_, fast, _c) in FUNCTIONS.items()}}
_CAREFUL = {**_VALUES, "_pow": _pow, "_div": _div,
            **{f"_f_{n}": careful for n, (_, _f, careful) in FUNCTIONS.items()}}


# --------------------------------------------------------------------------- #
# Expressions
# --------------------------------------------------------------------------- #
_TOKEN = re.compile(r"\s*(?:(?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
                    r"|(?P<name>[A-Za-z_]\w*)"
                    r"|(?P<op>\*\*|&&|\|\||<=|>=|==|!=|[-+*/^()<>,]))")
_COMPARISONS = ("<", ">", "<=", ">=", "==", "!=")


@dataclass(frozen=True)
class _Code:
    """A piece of Python source: a number's, or a condition's."""

    src: str
    condition: bool = False

    @property
    def number(self) -> str:
        return f"(1.0 if {self.src} else 0.0)" if self.condition else self.src

    @property
    def test(self) -> str:
        return self.src if self.condition else f"({self.src} != 0.0)"


class _Parser:
    """One BNGL expression as Python source.

    ``resolve(name, called)`` gives the source of a name, written as ``name()`` when
    ``called``; it raises :class:`Unsupported` for one it does not know."""

    def __init__(self, text: str, resolve):
        self.text, self.resolve = text, resolve
        self.tokens: list[tuple[str, str]] = []
        at, end = 0, len(text.rstrip())
        while at < end:
            m = _TOKEN.match(text, at)
            if m is None:
                raise Unsupported(f"cannot read {text[at:at + 20].strip()!r} in {_short(text)}")
            self.tokens.append((m.lastgroup, m.group(m.lastgroup)))
            at = m.end()
        self.at = 0

    def peek(self) -> str | None:
        """The next token where it is an operator, else None."""
        if self.at < len(self.tokens) and self.tokens[self.at][0] == "op":
            return self.tokens[self.at][1]
        return None

    def take(self, *ops: str) -> str | None:
        op = self.peek()
        if op in ops:
            self.at += 1
            return op
        return None

    def expect(self, op: str) -> None:
        if self.take(op) is None:
            raise Unsupported(f"expected {op!r} in {_short(self.text)}")

    def parse(self) -> _Code:
        code = self.either()
        if self.at != len(self.tokens):
            raise Unsupported(f"cannot read {self.tokens[self.at][1]!r} in {_short(self.text)}")
        return code

    def either(self) -> _Code:
        return self.logical("||", " or ", lambda: self.logical("&&", " and ", self.comparison))

    def logical(self, op: str, word: str, operand) -> _Code:
        parts = [operand()]
        while self.take(op):
            parts.append(operand())
        return parts[0] if len(parts) == 1 else \
            _Code("(" + word.join(p.test for p in parts) + ")", condition=True)

    def comparison(self) -> _Code:
        left = self.sum()
        op = self.take(*_COMPARISONS)
        if op is None:
            return left
        right = self.sum()
        if self.peek() in _COMPARISONS:
            raise Unsupported(f"a comparison of a comparison in {_short(self.text)}")
        return _Code(f"({left.number} {op} {right.number})", condition=True)

    def sum(self) -> _Code:
        return self.chain(("+", "-"), self.product)

    def product(self) -> _Code:
        return self.chain(("*", "/"), self.unary)

    def chain(self, ops: tuple[str, ...], operand) -> _Code:
        # Written flat, not nested: Python limits how deeply parentheses nest, and a
        # generated function may add hundreds of terms.
        first = operand()
        if self.peek() not in ops:
            return first
        src = first.number
        while op := self.take(*ops):
            src += f" {op} {operand().number}"
        return _Code(f"({src})")

    def unary(self) -> _Code:
        op = self.take("-", "+")
        if op is None:
            return self.power()
        inner = self.unary()
        return _Code(f"(-{inner.number})") if op == "-" else _Code(inner.number)

    def power(self) -> _Code:
        base = self.atom()
        if self.take("^", "**") is None:
            return base
        return _Code(f"_pow({base.number}, {self.unary().number})")

    def atom(self) -> _Code:
        if self.at >= len(self.tokens):
            raise Unsupported(f"{_short(self.text)} ends too soon")
        kind, value = self.tokens[self.at]
        self.at += 1
        if kind == "num":
            return _Code(_literal(float(value)))
        if kind == "name":
            return self.call(value) if self.take("(") else _Code(self.resolve(value, False))
        if value == "(":
            inner = self.either()
            self.expect(")")
            return inner
        raise Unsupported(f"cannot read {value!r} in {_short(self.text)}")

    def call(self, name: str) -> _Code:
        args = []
        if self.take(")") is None:
            args.append(self.either())
            while self.take(","):
                args.append(self.either())
            self.expect(")")
        if name == "if":
            if len(args) != 3:
                raise Unsupported(f"if takes 3 arguments, in {_short(self.text)}")
            # Only the branch taken is evaluated.
            return _Code(f"({args[1].number} if {args[0].test} else {args[2].number})")
        if not args:
            return _Code(self.resolve(name, True))
        if name not in FUNCTIONS:
            raise Unsupported(f"{name}(...) is not evaluated (in {_short(self.text)})")
        takes = FUNCTIONS[name][0]
        if takes is not None and len(args) != takes:
            raise Unsupported(f"{name} takes {takes} argument{'s' if takes != 1 else ''}, "
                              f"in {_short(self.text)}")
        if len(args) == 1 and takes is None:
            return args[0]
        return _Code(f"_f_{name}({', '.join(a.number for a in args)})")


def _short(text: str) -> str:
    text = " ".join(text.split())
    return repr(text if len(text) <= 80 else text[:77] + "...")


def _literal(v: float) -> str:
    """A number as source."""
    if math.isfinite(v):
        return repr(float(v))
    return "_nan" if math.isnan(v) else "_inf" if v > 0 else "(-_inf)"


class _CDivision(ast.NodeTransformer):
    """Each division as a call of ``_div``, which divides by zero as C does."""

    def visit_BinOp(self, node):
        self.generic_visit(node)
        if not isinstance(node.op, ast.Div):
            return node
        return ast.copy_location(ast.Call(ast.Name("_div", ast.Load()),
                                          [node.left, node.right], []), node)


def _run(source: str, name: str, *, careful: bool):
    """``name`` as ``source`` defines it: in Python's own arithmetic, which raises
    where C gives an infinity or a NaN, or, ``careful``, in C's."""
    try:
        tree = ast.parse(source)
        if careful:
            tree = ast.fix_missing_locations(_CDivision().visit(tree))
        code = compile(tree, "<a network's rates>", "exec")
    except (SyntaxError, RecursionError, MemoryError) as exc:
        raise Unsupported(f"an expression is too deeply nested for Python to compile "
                          f"({type(exc).__name__})") from exc
    scope = dict(_CAREFUL if careful else _FAST)
    exec(code, scope)  # noqa: S102 - source this module wrote; no text of a model file
    return scope[name]


def _number(src: str) -> float:
    return float(_run(f"value = {src}", "value", careful=True))


def evaluate(text: str, values: dict[str, float]) -> float:
    """A BNGL expression's value over ``values``, with C's arithmetic."""
    def resolve(name: str, called: bool) -> str:
        if not called and name in values:
            return _literal(values[name])
        if not called and name in CONSTANTS:
            return repr(CONSTANTS[name])
        raise Unsupported(f"unknown name {name + ('()' if called else '')!r} in {_short(text)}")

    return _number(_Parser(text, resolve).parse().number)


# --------------------------------------------------------------------------- #
# The network
# --------------------------------------------------------------------------- #
_RATE_LAWS = re.compile(r"^(?:\S+\*)?(Sat|MM|Hill|Arrhenius|FunctionProduct)\b")


@dataclass
class Equations:
    """A ``.net``'s ODEs, read but not yet built into arrays."""

    species: list[str] = field(default_factory=list)
    fixed: list[bool] = field(default_factory=list)
    initial: np.ndarray = field(default_factory=lambda: np.zeros(0))
    reactants: list[tuple[int, ...]] = field(default_factory=list)
    products: list[tuple[int, ...]] = field(default_factory=list)
    # Each reaction's rate where it is a number, and NaN where it is computed.
    constant: np.ndarray = field(default_factory=lambda: np.zeros(0))
    # The reactions whose rate is computed, the observables that reads (each a list
    # of (species, weight)), and the source of the function that computes it.
    computed: list[int] = field(default_factory=list)
    observables: list[list[tuple[int, float]]] = field(default_factory=list)
    source: str = ""
    reads_time: bool = False
    # Where parameters vary: their names and values as the file has them, the source of
    # the function of them that computes what a set of them decides, the reactions
    # whose constant rate and the species whose initial amount it gives, in its order.
    vary: tuple[str, ...] = ()
    nominal: dict[str, float] = field(default_factory=dict)
    setup: str = ""
    set_rates: list[int] = field(default_factory=list)
    set_initial: list[int] = field(default_factory=list)


def _split(line: str, n: int, what: str) -> list[str]:
    parts = line.split(None, n - 1)
    if len(parts) < n:
        raise Unsupported(f"bad {what} line {line!r}")
    return parts


def _groups(lines: list[str], n_species: int) -> dict[str, list[tuple[int, float]]]:
    out: dict[str, list[tuple[int, float]]] = {}
    for line in lines:
        parts = line.split(None, 2)
        if len(parts) < 2:
            raise Unsupported(f"bad group line {line!r}")
        members = []
        for tok in parts[2].split(",") if len(parts) == 3 else []:
            weight, _, index = tok.strip().rpartition("*")
            try:
                i, w = int(index) - 1, float(weight) if weight else 1.0
            except ValueError:
                raise Unsupported(f"bad group line {line!r}") from None
            if not 0 <= i < n_species:
                raise Unsupported(f"group {parts[1]} names species {index}, which is not defined")
            members.append((i, w))
        out[parts[1]] = members
    return out


class _Rates:
    """Writes the one Python function that computes every rate that is not a number.

    A name is a parameter (written as its value), an observable (``o0``, ``o1``, ...,
    in the order first read), a function (``f0``, ... computed once, in the order they
    need each other; a number where it reads no observable and no time) or time.

    With parameters that vary (``per_set``: their identifiers and those of what
    derives from them) there is a second function, ``setup``, of those parameters: it
    computes each value one set of them decides (``set_lines``), a function of
    parameters alone (``s0``, ...) among them."""

    def __init__(self, parameters: dict[str, float], groups, functions: dict[str, str | None],
                 per_set: dict[str, str] | None = None):
        self.parameters, self.groups, self.functions = parameters, groups, functions
        self.observables: dict[str, str] = {}
        self.values: dict[str, float] = {}  # a function that is a number
        self.names: dict[str, str] = {}  # a function that is computed: its identifier
        self.lines: list[str] = []
        self.per_set = dict(per_set or {})  # what a parameter set decides: its identifier
        self.set_lines: list[str] = []
        self.read_per_set: dict[str, None] = {}  # the identifiers the rates read, in order
        self.reads_time = False
        self._varies = False
        self._by_set: dict[str, None] = {}
        self._stack: list[str] = []

    def resolve(self, name: str, called: bool) -> str:
        if name in self.per_set and (name in self.functions or not called):
            self._by_set[self.per_set[name]] = None
            return self.per_set[name]
        if name in self.functions:
            return self.function(name)
        if name in self.groups:  # BNGL reads an observable written ``name()`` too
            self._varies = True
            return self.observables.setdefault(name, f"o{len(self.observables)}")
        if not called and name in self.parameters:
            return _literal(self.parameters[name])
        if name == "time" and called:
            self._varies = self.reads_time = True
            return "t"
        if not called and name in CONSTANTS:
            return repr(CONSTANTS[name])
        raise Unsupported(f"unknown {'function' if called else 'name'} {name!r}")

    def expression(self, text: str) -> tuple[str, bool, bool]:
        """An expression's source, whether it reads an observable or the time, and
        whether a parameter that varies decides it."""
        outer, self._varies = (self._varies, self._by_set), False
        self._by_set = {}
        src = _Parser(text, self.resolve).parse().number
        varies, by_set = self._varies, self._by_set
        self._varies, self._by_set = outer[0] or varies, outer[1]
        if varies:  # computed with the state, from these
            self.read_per_set.update(by_set)
        return src, varies, bool(by_set)

    def function(self, name: str) -> str:
        if name in self.values:
            return _literal(self.values[name])
        if name in self.names:
            self._varies = True
            return self.names[name]
        if name in self._stack:
            raise Unsupported(f"function {name} reads itself")
        body = self.functions[name]
        if body is None:
            raise Unsupported(f"{name} is a local function (one with arguments)")
        self._stack.append(name)
        src, varies, by_set = self.expression(body)
        self._stack.pop()
        if not varies and by_set:
            self.per_set[name] = f"s{len(self.set_lines)}"
            self.set_lines.append(f"    {self.per_set[name]} = {src}")
            return self.resolve(name, True)
        if not varies:
            self.values[name] = _number(src)
            return self.function(name)
        self.names[name] = f"f{len(self.names)}"
        self.lines.append(f"    {self.names[name]} = {src}")
        return self.function(name)


def read(text: str, vary: tuple[str, ...] = ()) -> Equations:
    """The ODEs of a ``.net`` file's text, with the parameters named in ``vary`` (each
    written as a number in the file) left as inputs; raises :class:`Unsupported` with
    the reason where this module does not write them."""
    try:
        return _read(text, tuple(vary))
    except (NetFileError, RecursionError) as exc:
        raise Unsupported(str(exc) or type(exc).__name__) from exc


def _derived(expr: str, parameters: dict[str, float], per_set: dict[str, str]
             ) -> tuple[str, bool]:
    """A parameter's or an initial amount's source over the parameters, and whether one
    that varies decides it."""
    rates = _Rates(parameters, {}, {}, per_set)
    src, _, by_set = rates.expression(expr)
    return src, by_set


def _read(text: str, vary: tuple[str, ...]) -> Equations:
    blocks = _blocks(text)
    parameters: dict[str, float] = {}
    # What a set of the varied parameters decides: each name's identifier in ``setup``
    # (``p0``, ... a varied parameter, ``d0``, ... one derived from them), and its lines.
    per_set = {name: f"p{k}" for k, name in enumerate(vary)}
    setup: list[str] = []
    for line in blocks.get("parameters", []):
        _, name, expr = _split(line, 3, "parameter")
        parameters[name] = evaluate(expr, parameters)
        if per_set and name not in per_set:
            src, by_set = _derived(expr, parameters, per_set)
            if by_set:
                per_set[name] = f"d{len(setup)}"
                setup.append(f"    {per_set[name]} = {src}")
    missing = [name for name in vary if name not in parameters]
    if missing:
        raise ValueError(f"no parameter named {', '.join(missing)}")
    eq = Equations(vary=vary, nominal={name: parameters[name] for name in vary})
    initial, set_initial = [], []
    for line in blocks.get("species", []):
        _, name, amount = _split(line, 3, "species")
        name, fixed = _fixed_name(name)
        eq.species.append(name)
        eq.fixed.append(fixed)
        if per_set:
            src, by_set = _derived(amount, parameters, per_set)
            if by_set:
                eq.set_initial.append(len(initial))
                set_initial.append(src)
        initial.append(evaluate(amount, parameters))
    if not eq.species:
        raise Unsupported("the network has no species")
    eq.initial = np.asarray(initial, dtype=float)
    functions: dict[str, str | None] = {}
    for line in blocks.get("functions", []):
        _, head, body = _split(line, 3, "function")
        # A global function is written ``name()``; one with arguments is local.
        functions[head.split("(", 1)[0]] = body if head.endswith("()") else None
    rates = _Rates(parameters, _groups(blocks.get("groups", []), len(eq.species)), functions,
                   per_set)

    constant, results, set_rates = [], [], []
    known: dict[str, tuple[str, bool, bool, float]] = {}  # a rate as written, read once
    for line in blocks.get("reactions", []):
        index, reactants, products, rate = _split(line, 4, "reaction")
        r, p = _indices(reactants), _indices(products)
        if any(i >= len(eq.species) for i in (*r, *p)):
            raise Unsupported(f"reaction {index} names a species that is not defined")
        rate = rate.strip()
        if rate not in known:
            law = _RATE_LAWS.match(rate)
            if law:
                raise Unsupported(f"reaction {index} has a {law.group(1)} rate law")
            src, varies, by_set = rates.expression(rate)
            known[rate] = (src, varies, by_set,
                           math.nan if varies or by_set else _number(src))
        src, varies, by_set, value = known[rate]
        if varies:
            eq.computed.append(len(eq.reactants))
            results.append(src)
        elif by_set:
            eq.set_rates.append(len(eq.reactants))
            set_rates.append(src)
        constant.append(value)
        eq.reactants.append(r)
        eq.products.append(p)
    eq.constant = np.asarray(constant, dtype=float)
    eq.observables = [rates.groups[name] for name in rates.observables]
    eq.reads_time = rates.reads_time
    if results:
        args = ", ".join(["t", *rates.observables.values(), *rates.read_per_set])
        eq.source = "\n".join([f"def rates({args}):", *rates.lines,
                               f"    return ({', '.join(results)},)"])
        _run(eq.source, "rates", careful=True)
    if vary:
        returned = (f"[{', '.join(values)}]" for values in (set_rates, set_initial))
        read_by_rates = "".join(f"{name}, " for name in rates.read_per_set)
        eq.setup = "\n".join([
            f"def setup({', '.join(per_set[name] for name in vary)}):", *setup,
            *rates.set_lines, f"    return {', '.join(returned)}, ({read_by_rates})"])
        _run(eq.setup, "setup", careful=True)
    return eq


def refusal(net: str | Path) -> str | None:
    """Why this module does not write a ``.net`` file's right-hand side, or None
    where it does."""
    try:
        read(Path(net).read_text(encoding="utf-8"))
    except Unsupported as exc:
        return str(exc)
    return None


# --------------------------------------------------------------------------- #
# The right-hand side
# --------------------------------------------------------------------------- #
def _matrix(rows, cols, values, shape: tuple[int, int]):
    """A matrix from its entries, repeated ones added: dense up to ``DENSE_CELLS``
    cells, else SciPy's CSR."""
    if shape[0] * shape[1] <= DENSE_CELLS:
        out = np.zeros(shape)
        np.add.at(out, (np.asarray(rows, dtype=int), np.asarray(cols, dtype=int)), values)
        return out
    from scipy.sparse import coo_array

    out = coo_array((np.asarray(values, dtype=float), (rows, cols)), shape=shape).tocsr()
    out.eliminate_zeros()
    return out


class NumpyRHS:
    """``f(t, y)`` of a ``.net``, as a callable; ``initial`` is its initial state and
    ``species`` its species' names, both in the file's order."""

    def __init__(self, equations: Equations):
        eq = self.equations = equations
        n, m = len(eq.species), len(eq.reactants)
        self.species, self.initial = eq.species, eq.initial
        rows, cols, values = [], [], []
        for j, (reactants, products) in enumerate(zip(eq.reactants, eq.products)):
            for members, sign in ((reactants, -1.0), (products, 1.0)):
                for i in members:
                    if not eq.fixed[i]:
                        rows.append(i)
                        cols.append(j)
                        values.append(sign)
        self._stoichiometry = _matrix(rows, cols, values, (n, m))
        # Each reaction's reactants, one array per place; a place a reaction leaves
        # empty reads the extra last entry of the state, which is 1.
        order = max((len(r) for r in eq.reactants), default=0)
        self._reactants = [np.array([r[k] if k < len(r) else n for r in eq.reactants],
                                    dtype=np.intp) for k in range(order)]
        self._state = np.ones(n + 1)
        self._constant = eq.constant.copy()
        self._computed = np.asarray(eq.computed, dtype=np.intp)
        self._fast = None
        if eq.source:
            members = [(k, i, w) for k, group in enumerate(eq.observables) for i, w in group]
            self._groups = _matrix([k for k, _, _ in members], [i for _, i, _ in members],
                                   [w for _, _, w in members], (len(eq.observables), n))
            self._fast = _run(eq.source, "rates", careful=False)
            self._careful = _run(eq.source, "rates", careful=True)
        if eq.vary:
            self._setup = _run(eq.setup, "setup", careful=True)
            self.set_parameters(eq.nominal)

    @classmethod
    def from_net(cls, net: str | Path, vary: tuple[str, ...] = ()) -> NumpyRHS:
        return cls(read(Path(net).read_text(encoding="utf-8"), vary))

    def set_parameters(self, values: dict[str, float]) -> None:
        """Take one value of each parameter that varies: computes the rates and initial
        amounts they decide, and ``initial`` with them."""
        eq = self.equations
        rates, initial, read_by_rates = self._setup(*[float(values[name]) for name in eq.vary])
        self._constant[eq.set_rates] = rates
        self.initial = eq.initial.copy()
        self.initial[eq.set_initial] = initial
        if self._fast is not None:
            # The rates function's last arguments, given as their defaults: it is called
            # with the time and the observables, as it is where no parameter varies.
            self._fast.__defaults__ = self._careful.__defaults__ = read_by_rates

    def __call__(self, t: float, y: np.ndarray) -> np.ndarray:
        rates = self._constant
        if self._fast is not None:
            observables = (self._groups @ y).tolist()
            try:
                values = self._fast(t, *observables)
            except (ArithmeticError, ValueError):
                # Python raised where C gives an infinity or a NaN.
                values = self._careful(t, *observables)
            rates[self._computed] = values
        state = self._state
        state[:-1] = y
        for k, reactants in enumerate(self._reactants):
            rates = rates * state[reactants]
        return self._stoichiometry @ rates

    def describe(self) -> dict[str, Any]:
        """What was built, for a result's record."""
        return {"version": VERSION, "computed_rates": len(self.equations.computed),
                "stoichiometry": "dense" if isinstance(self._stoichiometry, np.ndarray)
                else "sparse (CSR)"}
