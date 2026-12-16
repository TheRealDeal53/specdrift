"""Turn repeated old/new executions of one example into a single, explainable verdict."""

from __future__ import annotations

import math
import re

from .models import Example, ExecResult, Verdict, VerdictKind

# Exceptions that indicate the environment, not the library under test, is at fault.
ENV_EXCEPTIONS = {"ModuleNotFoundError", "ImportError", "PermissionError", "ProcessDied", "MemoryError"}


def _norm(text: str) -> str:
    return " ".join(text.split())


def doc_mismatch(example: Example, run: ExecResult) -> bool:
    """For doctest-style examples: does the run disagree with the output written in the docs?"""
    if not example.expected or not run.ok:
        return False
    observed = {line: text for line, text in run.observations}
    printed = _norm(run.stdout)
    for line, expected in example.expected:
        if line in observed:
            if _norm(observed[line]) != _norm(expected):
                return True
        elif _norm(expected) not in printed:
            return True
    return False


def _describe(r: ExecResult) -> str:
    if r.status == "timeout":
        return "timed out"
    if r.ok:
        return "ran cleanly"
    where = f" at line {r.exc_line}" if r.exc_line else ""
    return f"{r.exc_type}{where}: {r.exc_message}"


def _first_difference(a: ExecResult, b: ExecResult) -> str:
    for (la, va), (lb, vb) in zip(a.observations, b.observations):
        if va != vb:
            return f"line {la} value {va!r} became {vb!r}"
    if len(a.observations) != len(b.observations):
        return f"{len(a.observations)} observed values became {len(b.observations)}"
    if a.stdout != b.stdout:
        la, lb = a.stdout.splitlines(), b.stdout.splitlines()
        for x, y in zip(la, lb):
            if x != y:
                return f"printed {x!r} became {y!r}"
        return "printed output length changed"
    return "output differs"


# Scalar wrappers a library may add to reprs without changing the value, e.g. NumPy 2
# (NEP 51) prints np.float64(1.5) where 1.x printed 1.5, and np.True_ where it printed True.
_SCALAR_REPR = re.compile(
    r"\bnp\.(?:float|int|uint|complex|bool|str|bytes|longdouble|clongdouble|datetime64|timedelta64)\d*_?"
    r"\(((?:[^()]|\([^()]*\))*)\)")
_BOOL_SCALAR = re.compile(r"\bnp\.(True|False)_")
_NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
# Printed floats are already rounded (NumPy shows 8 significant digits), so differences
# below these tolerances are rounding noise, not behaviour.
FLOAT_ABS_TOL = 1e-9
FLOAT_REL_TOL = 1e-6
_PY_COMPLEX = re.compile(r"\(([-+]?[\d.]+(?:e[-+]?\d+)?[-+][\d.]+(?:e[-+]?\d+)?j)\)")


def _strip_scalar_repr(text: str) -> str:
    text = re.sub(r"\bnumpy\.(?=[a-z_]+\d*\()", "np.", text)
    prev = None
    while prev != text:
        prev, text = text, _SCALAR_REPR.sub(r"\1", text)
    # Python prints a bare complex as (1-2j); np.complex128(1-2j) carries no parentheses.
    return _PY_COMPLEX.sub(r"\1", _BOOL_SCALAR.sub(r"\1", text))


def _numerically_equal(a: str, b: str) -> bool:
    """Same text once numbers are masked, and every number within float tolerance."""
    if _NUMBER.sub("#", a).replace(" ", "") != _NUMBER.sub("#", b).replace(" ", ""):
        return False
    na, nb = _NUMBER.findall(a), _NUMBER.findall(b)
    if len(na) != len(nb):
        return False
    return all(math.isclose(float(x), float(y), rel_tol=FLOAT_REL_TOL, abs_tol=FLOAT_ABS_TOL) for x, y in zip(na, nb))


def cosmetic_difference(o: ExecResult, n: ExecResult) -> str | None:
    """Why two successful runs differ only cosmetically, or None if the difference is real."""
    if len(o.observations) != len(n.observations) or [l for l, _ in o.observations] != [l for l, _ in n.observations]:
        return None
    pairs = [(str(a), str(b)) for (_, a), (_, b) in zip(o.observations, n.observations)] + [(o.stdout, n.stdout)]
    reasons = set()
    for a, b in pairs:
        if a == b:
            continue
        sa, sb = _strip_scalar_repr(a), _strip_scalar_repr(b)
        if sa == sb:
            reasons.add("scalar repr")
        elif _numerically_equal(sa, sb):
            reasons.add("float rounding")
        else:
            return None
    return " and ".join(sorted(reasons)) or None


def classify(example: Example, old: list[ExecResult], new: list[ExecResult]) -> Verdict:
    if not old or not new:
        raise ValueError("classify needs at least one run per side")

    def v(kind: VerdictKind, reason: str) -> Verdict:
        return Verdict(example.id, kind, reason, old, new, doc_mismatch=doc_mismatch(example, old[0]))

    if any(r.status == "timeout" for r in old + new):
        side = "old" if any(r.status == "timeout" for r in old) else "new"
        return v(VerdictKind.TIMEOUT, f"timed out on the {side} release")

    # Nondeterminism inside one environment means old/new differences prove nothing.
    for side, runs in (("old", old), ("new", new)):
        if len({r.fingerprint() for r in runs}) > 1:
            diff = _first_difference(runs[0], next(r for r in runs if r.fingerprint() != runs[0].fingerprint()))
            return v(VerdictKind.FLAKY, f"output varies between identical runs on the {side} release ({diff})")

    o, n = old[0], new[0]
    if not o.ok:
        if o.exc_type in ENV_EXCEPTIONS and not n.ok and n.exc_type == o.exc_type:
            return v(VerdictKind.ENV_FAILURE, f"fails on both releases for environmental reasons: {_describe(o)}")
        if n.ok:
            return v(VerdictKind.FIXED, f"failed on old release ({_describe(o)}), passes on new")
        return v(VerdictKind.PREEXISTING_FAILURE, f"already failing on old release: {_describe(o)}")
    if not n.ok:
        return v(VerdictKind.BROKEN, f"ran on old release, fails on new: {_describe(n)}")
    if o.fingerprint() != n.fingerprint():
        cosmetic = cosmetic_difference(o, n)
        if cosmetic:
            return v(VerdictKind.COSMETIC_CHANGE,
                     f"output differs only by {cosmetic}: {_first_difference(o, n)}")
        return v(VerdictKind.BEHAVIOR_CHANGE, f"runs on both releases but {_first_difference(o, n)}")
    return v(VerdictKind.PASS, "identical observable behaviour on both releases")
