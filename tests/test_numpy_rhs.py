"""The right-hand side the harness writes in NumPy from a ``.net``
(``bench.numpy_rhs``), by hand-computed derivatives and, over the test networks,
against BNGsim's own evaluator."""

from __future__ import annotations

import math

import numpy as np
import pytest

from bench import netfile, numpy_rhs
from bench.numpy_rhs import Unsupported


def _net(*, parameters=(), functions=(), species=("A() 10", "B() 3"),
         reactions=("1 2 k1",), groups=()) -> str:
    out = []
    for block, lines in (("parameters", parameters), ("functions", functions),
                         ("species", species), ("reactions", reactions), ("groups", groups)):
        out += [f"begin {block}", *(f"    {i} {x}" for i, x in enumerate(lines, 1)),
                f"end {block}"]
    return "\n".join(out) + "\n"


def _rhs(**blocks) -> numpy_rhs.NumpyRHS:
    return numpy_rhs.NumpyRHS(numpy_rhs.read(_net(**blocks)))


def _value(text: str, **names) -> float:
    return numpy_rhs.evaluate(text, names)


# ---------------------------------------------------------------- expressions

@pytest.mark.parametrize("text, want", [
    ("1+2*3", 7.0),
    ("8/2/2", 2.0),          # left to right
    ("10-3-2", 5.0),
    ("-2^2", -4.0),          # the power first, as BioNetGen and Python read it
    ("2^-1", 0.5),
    ("2**3", 8.0),
    ("(1+2)*3", 9.0),
    (".5e1 + 5.", 10.0),
    ("ln(_e)", 1.0),
    ("log10(1000)", 3.0),
    ("log2(8)", 3.0),
    ("2*asin(1)", math.pi),
    ("max(1,5,3) - min(2,4)", 3.0),
    ("max(4)", 4.0),
    ("abs(-3)", 3.0),
    ("sum(1,2,3) + avg(1,2,6)", 9.0),
    ("asinh(sinh(2)) + acosh(cosh(3)) + atanh(tanh(0.5))", 5.5),
    ("rint(2.5)", 3.0),      # a half goes up, where C's and Python's go to even
    ("rint(-2.5)", -2.0),
    ("rint(2.4)", 2.0),
    ("if(1>2, 10, 20)", 20.0),
    ("if(3, 10, 20)", 10.0),  # any number but 0 is true
    ("(2>1)+(2>=2)+(1<0)", 2.0),  # a comparison is 1 or 0
    ("(1<2)&&(3<2)", 0.0),
    ("(1<2)||(3<2)", 1.0),
    ("2&&3", 1.0),           # 1, not Python's 3
    ("1==1", 1.0),
    ("1!=1", 0.0),
])
def test_an_expression_has_its_bngl_value(text, want):
    assert _value(text) == pytest.approx(want, rel=1e-15)


@pytest.mark.parametrize("text, want", [
    ("1/0", math.inf), ("-1/0", -math.inf), ("0/0", math.nan), ("0^-1", math.inf),
    ("(-8)^(1/3)", math.nan),  # not a complex number
    ("exp(1000)", math.inf), ("10^400", math.inf), ("(-10)^401", -math.inf),
    ("ln(0)", -math.inf), ("ln(-1)", math.nan), ("sqrt(-1)", math.nan),
    ("asin(2)", math.nan), ("acosh(0)", math.nan), ("atanh(-1)", -math.inf),
    ("atanh(2)", math.nan), ("sinh(-1000)", -math.inf), ("cosh(1000)", math.inf),
    ("1e999", math.inf),
])
def test_arithmetic_is_cs_not_an_exception(text, want):
    got = _value(text)
    assert got == want or (math.isnan(want) and math.isnan(got))


def test_only_the_branch_taken_is_evaluated():
    assert _value("if(x>0, ln(x), 0)", x=0.0) == 0.0


def test_a_name_that_is_a_python_word_is_a_name():
    assert _value("lambda*class", **{"lambda": 2.0, "class": 3.0}) == 6.0


@pytest.mark.parametrize("text, why", [
    ("log(2)", "log(...) is not evaluated"),  # BNGL has ln, log2 and log10
    ("1<2<3", "comparison of a comparison"),
    ("!x", "cannot read"),
    ("mratio(1,2,3)", "mratio"),
    ("exp(1,2)", "takes 1 argument"),
    ("if(1,2)", "takes 3 arguments"),
    ("nosuch", "unknown name 'nosuch'"),
    ("1+", "ends too soon"),
    ("(1+2", "expected ')'"),
    ("1 2", "cannot read"),
    ("x.real", "cannot read"),
    ("'a'", "cannot read"),
    ("__import__(1)", "__import__"),
    ("x[0]", "cannot read"),
    ("open(1)", "open"),
])
def test_what_is_not_bngl_arithmetic_is_refused_with_the_reason(text, why):
    with pytest.raises(Unsupported, match=None) as exc:
        _value(text, x=1.0)
    assert why in str(exc.value)


def test_compiled_code_sees_no_builtins():
    for scope in (numpy_rhs._FAST, numpy_rhs._CAREFUL):
        assert scope["__builtins__"] == {}


def test_a_long_sum_compiles():
    names = {f"p{i}": 1.0 for i in range(150)}
    assert _value("+".join(names), **names) == 150.0


# ---------------------------------------------------------------- the network

def test_mass_action_by_hand():
    # A + A -> B at k1 = 0.5 (2 A lost, 1 B made), B -> 0 at 2, 0 -> A at 7.
    f = _rhs(parameters=("k 1", "k1 k/2"),
             reactions=("1,1 2 k1", "2 0 2*k", "0 1 7"))
    a, b = 10.0, 3.0
    assert f.initial.tolist() == [a, b]
    np.testing.assert_allclose(f(0.0, f.initial),
                               [-2 * 0.5 * a * a + 7, 0.5 * a * a - 2 * b], rtol=1e-15)
    assert f.describe()["computed_rates"] == 0


def test_a_catalyst_counts_in_the_rate_and_does_not_change():
    f = _rhs(parameters=("k1 0.1",), reactions=("1,2 1 k1",))
    np.testing.assert_allclose(f(0.0, np.array([10.0, 3.0])), [0.0, -3.0])


@pytest.mark.parametrize("name", ["$A()", "@c::$A()"])
def test_a_fixed_species_never_changes(name):
    f = _rhs(parameters=("k1 0.1",), species=(f"{name} 10", "B() 3"),
             reactions=("1 2 k1",))
    np.testing.assert_allclose(f(0.0, f.initial), [0.0, 1.0])


def test_a_functional_rate_reads_the_observables_time_and_other_functions():
    f = _rhs(parameters=("k1 0.5", "K 4"),
             functions=("sat() Btot/(K+Btot)", "rate() k1*sat()*(1+time())",
                        "fixed() 2*K", "unused() log(3)"),
             reactions=("1 2 rate()", "2 1 fixed()", "1 0 0.5*sat()"),
             groups=("Btot 2*2,1", "Unread 1"))
    a, b, t = 10.0, 3.0, 1.5
    total = 2 * b + a
    sat = total / (4 + total)
    v = [0.5 * sat * (1 + t) * a, 8 * b, 0.5 * sat * a]
    np.testing.assert_allclose(f(t, np.array([a, b])), [-v[0] + v[1] - v[2], v[0] - v[1]],
                               rtol=1e-14)
    # A function that reads no observable and no time is a number, read once; only the
    # observable a rate needs is computed.
    assert f.equations.computed == [0, 2]
    assert len(f.equations.observables) == 1 and f.equations.reads_time


def test_time_is_a_function_and_t_is_whatever_the_model_calls_t():
    f = _rhs(functions=("g() 2*time()",), reactions=("0 1 g()",))
    assert f(3.0, f.initial)[0] == 6.0
    blocks = {"functions": ("g() 2*t",), "reactions": ("0 1 g()",)}
    f = _rhs(**blocks, groups=("t 2",))
    assert f(100.0, f.initial)[0] == 6.0  # the observable t, B's amount
    with pytest.raises(Unsupported, match="unknown name 't'"):  # as BNGsim refuses it
        _rhs(**blocks)


def test_an_observable_may_be_written_with_parentheses():
    f = _rhs(functions=("g() 1-Btot()",), reactions=("0 1 g()",), groups=("Btot 2",))
    assert f(0.0, f.initial)[0] == -2.0


def test_a_rate_that_divides_by_zero_is_not_an_exception():
    f = _rhs(functions=("g() 1/Btot",), reactions=("0 1 g()",), groups=("Btot 2",))
    assert f(0.0, np.array([1.0, 0.0]))[0] == math.inf
    # and the next evaluation is an ordinary one
    assert f(0.0, np.array([1.0, 4.0]))[0] == 0.25


def test_a_derivative_is_the_callers_to_keep():
    """A solver may hold one derivative while it asks for the next."""
    f = _rhs(parameters=("k1 0.1",), functions=("g() Btot",),
             reactions=("1 2 k1", "0 1 g()"), groups=("Btot 2",))
    first = f(0.0, np.array([10.0, 3.0]))
    kept = first.copy()
    f(0.0, np.array([1.0, 1.0]))
    np.testing.assert_array_equal(first, kept)


@pytest.mark.parametrize("blocks, why", [
    ({"reactions": ("1 2 Sat k1 k1",)}, "Sat rate law"),
    ({"reactions": ("1 2 2*MM k1 k1",)}, "MM rate law"),
    ({"functions": ("g(x) 2*x",), "reactions": ("1 2 g(1)",)}, "g(...) is not evaluated"),
    ({"functions": ("g(x) 2*x", "h() 2*g()"), "reactions": ("1 2 h()",)}, "local function"),
    ({"functions": ("g() h()", "h() g()"), "reactions": ("1 2 g()",)}, "reads itself"),
    ({"functions": ("g() tfun('a.tfun', time)",), "reactions": ("1 2 g()",)}, "cannot read"),
    ({"reactions": ("1 2 nosuch",)}, "unknown name 'nosuch'"),
    ({"reactions": ("1 9 k1",)}, "not defined"),
    ({"species": ()}, "no species"),
])
def test_a_network_it_does_not_write_is_refused_with_the_reason(tmp_path, blocks, why):
    text = _net(**{"parameters": ("k1 0.1",), **blocks})
    with pytest.raises(Unsupported) as exc:
        numpy_rhs.read(text)
    assert why in str(exc.value)
    path = tmp_path / "m.net"
    path.write_text(text, encoding="utf-8")
    assert why in numpy_rhs.refusal(path)


def test_a_function_no_rate_reads_is_never_a_reason_to_refuse(tmp_path):
    path = tmp_path / "m.net"
    path.write_text(_net(parameters=("k1 0.1",), functions=("g() log(2)",)), encoding="utf-8")
    assert numpy_rhs.refusal(path) is None


def test_dense_and_sparse_products_agree(monkeypatch):
    blocks = {"parameters": ("k1 0.3",), "functions": ("g() Btot^2",),
              "reactions": ("1,1 2 k1", "2 1,1 g()", "2 0 1"), "groups": ("Btot 2*2,1",)}
    y = np.array([1.25, 0.75])
    dense = _rhs(**blocks)
    monkeypatch.setattr(numpy_rhs, "DENSE_CELLS", 0)
    sparse = _rhs(**blocks)
    assert dense.describe()["stoichiometry"] == "dense"
    assert sparse.describe()["stoichiometry"].startswith("sparse")
    np.testing.assert_allclose(sparse(0.0, y), dense(0.0, y), rtol=1e-15)


def test_it_agrees_with_bngsims_own_evaluator(tmp_path):
    """The same ``.net`` read by two readers that share no code: mass action, a
    repeated reactant, a fixed species, functions of observables and of time."""
    bngsim = pytest.importorskip("bngsim")
    path = tmp_path / "m.net"
    path.write_text(_net(
        parameters=("k1 0.02", "k2 1.5", "K 40", "n 2"),
        functions=("hill() Btot^n/(K^n+Btot^n)", "drive() k2*(1+0.5*sin(0.3*time()))",
                   "gate() if(Btot>20,hill(),0.1)"),
        species=("A() 100", "B() 10", "$S() 5", "C() 0"),
        reactions=("1,1 2 0.5*k1", "2 4 gate", "3 1 drive", "4,2 0 k1", "4 1,1 k2"),
        groups=("Btot 2,2*4",)), encoding="utf-8")
    f = numpy_rhs.NumpyRHS.from_net(path)
    m = bngsim.Model.from_net(str(path))
    np.testing.assert_allclose(f.initial, m.get_state(), rtol=1e-15)
    rng = np.random.default_rng(0)
    for t in (0.0, 1.3, 40.0):
        y = f.initial * rng.uniform(0.5, 2, 4) + rng.uniform(0, 30, 4)
        want = np.asarray(m.rhs(y, t))
        np.testing.assert_allclose(f(t, y), want, rtol=1e-12, atol=1e-12 * abs(want).max())


# ---------------------------------------------------------------- varied parameters

VARIED = dict(
    parameters=["k1 0.5", "k2 2*k1", "a0 10", "n 2", "Kd 3", "unused 7"],
    functions=["hill() vmax()*Atot^n/(Kd^n+Atot^n)", "vmax() 4*k2", "mixed() vmax()+n",
               "clock() k1*(1+sin(time()))"],
    species=["A() a0", "B() a0/4", "C() 1"],
    reactions=["1 2 k1", "2 3 k2", "3 1 hill", "2 1 vmax", "1 3 mixed", "2 3 clock",
               "3 2 0.25"],
    groups=["Atot 1,2*2"])


def test_varied_parameters_give_what_the_file_rewritten_with_their_values_does():
    """Through a derived parameter, a function of parameters alone, one of the state, one
    of the time, a constant rate and an initial amount."""
    text = _net(**VARIED)
    vary = ("k1", "a0", "n", "Kd")
    rhs = numpy_rhs.NumpyRHS(numpy_rhs.read(text, vary))
    y = np.array([3.0, 5.0, 7.0])
    for values in ({"k1": 0.5, "a0": 10.0, "n": 2.0, "Kd": 3.0},  # as written
                   {"k1": 0.7, "a0": 4.0, "n": 3.0, "Kd": 1.5},
                   {"k1": 0.1, "a0": 25.0, "n": 1.0, "Kd": 9.0}):
        rewritten = numpy_rhs.NumpyRHS(numpy_rhs.read(netfile.with_parameters(text, values)))
        rhs.set_parameters(values)
        np.testing.assert_allclose(rhs.initial, rewritten.initial, rtol=1e-15)
        for t in (0.0, 1.3):
            np.testing.assert_allclose(rhs(t, y), rewritten(t, y), rtol=1e-14)
    # Nothing is kept from one set to the next.
    rhs.set_parameters({"k1": 0.5, "a0": 10.0, "n": 2.0, "Kd": 3.0})
    np.testing.assert_array_equal(rhs(1.3, y), numpy_rhs.NumpyRHS(numpy_rhs.read(text))(1.3, y))


def test_varying_parameters_starts_at_the_files_values():
    text = _net(**VARIED)
    rhs, plain = (numpy_rhs.NumpyRHS(numpy_rhs.read(text, v)) for v in (("k1", "a0"), ()))
    y = np.array([3.0, 5.0, 7.0])
    np.testing.assert_array_equal(rhs.initial, plain.initial)
    np.testing.assert_array_equal(rhs(0.4, y), plain(0.4, y))


def test_what_a_parameter_set_decides_is_computed_once_not_at_every_evaluation():
    eq = numpy_rhs.read(_net(**VARIED), ("k1",))
    # vmax and k2 depend on k1 and not on the state: ``setup`` computes them.
    assert "_f_sin" in eq.source and "_f_sin" not in eq.setup
    assert "* 4" not in eq.source and "(4.0 * d0)" in eq.setup


def test_a_parameter_that_varies_is_one_the_file_has():
    with pytest.raises(ValueError, match="no parameter named nope"):
        numpy_rhs.read(_net(**VARIED), ("nope",))


def test_with_nothing_varied_the_equations_are_numbers_as_they_were():
    eq = numpy_rhs.read(_net(**VARIED))
    assert eq.vary == () and eq.setup == "" and not eq.set_rates and not eq.set_initial
    # Every argument is the time or an observable.
    assert eq.source.splitlines()[0] == "def rates(t, o0):"


def test_a_division_by_zero_in_a_parameter_set_is_not_an_exception():
    rhs = numpy_rhs.NumpyRHS(numpy_rhs.read(
        _net(parameters=["a 1", "b 1/(a-2)"], reactions=["1 2 b"]), ("a",)))
    with np.errstate(all="ignore"):
        rhs.set_parameters({"a": 2.0})
        assert np.isinf(rhs(0.0, np.array([1.0, 0.0]))).any()
