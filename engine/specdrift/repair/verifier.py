"""The source of truth for repairs. A proposed patch is accepted only if:

1. it is valid Python;
2. every ``assert`` in the original example is still present, unchanged and in order,
   and no assertion was added (a repair may not move the goalposts);
3. it runs on the NEW release without raising;
4. it reproduces the OLD release's observable behaviour: the same printed output and
   the same sequence of top-level values. An example with no assertion, output or
   top-level value gives nothing to check, so a repair of it is never called verified.

Passing all four makes a repair *verified*, not *approved*: a human still reviews it.
"""

from __future__ import annotations

import ast
import difflib
from dataclasses import asdict, dataclass, field

from ..envs import Env
from ..models import Example, ExecResult
from ..sandbox import Sandbox


def assertion_signature(code: str) -> list[str]:
    tree = ast.parse(code)
    return [ast.dump(n.test, annotate_fields=False) + "|" + (ast.dump(n.msg) if n.msg else "")
            for n in ast.walk(tree) if isinstance(n, ast.Assert)]


@dataclass
class RepairCheck:
    accepted: bool
    reasons: list[str] = field(default_factory=list)
    assertions_unchanged: bool = False
    runs_on_new: bool = False
    behavior_matches_old: bool = False
    result: ExecResult | None = None
    diff: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["result"] = self.result.to_dict() if self.result else None
        return d


def unified_diff(a: str, b: str) -> str:
    return "".join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), "original", "repaired"))


class RepairVerifier:
    def __init__(self, sandbox: Sandbox, new_env: Env):
        self.sandbox = sandbox
        self.new_env = new_env

    def check(self, example: Example, candidate: str, old_reference: ExecResult) -> RepairCheck:
        chk = RepairCheck(False, diff=unified_diff(example.code, candidate))
        if candidate.strip() == example.code.strip():
            chk.reasons.append("candidate is identical to the original")
            return chk
        try:
            before, after = assertion_signature(example.code), assertion_signature(candidate)
        except SyntaxError as exc:
            chk.reasons.append(f"candidate is not valid Python: {exc.msg} (line {exc.lineno})")
            return chk
        chk.assertions_unchanged = before == after
        if not chk.assertions_unchanged:
            if len(before) != len(after):
                chk.reasons.append(f"assertions were added or removed ({len(before)} before, {len(after)} after)")
            else:
                changed = sum(a != b for a, b in zip(before, after))
                chk.reasons.append(f"{changed} assertion(s) were rewritten; repairs may not change success criteria")
            return chk   # never execute a patch that rewrote its own success criteria

        res = self.sandbox.run_code(self.new_env, candidate, label=f"repair:{example.id}")
        chk.result = res
        chk.runs_on_new = res.ok
        if not res.ok:
            where = f" at line {res.exc_line}" if res.exc_line else ""
            chk.reasons.append(f"fails on new release: {res.exc_type}{where}: {res.exc_message}")
            return chk

        if not before and not old_reference.observations and not old_reference.stdout.strip():
            chk.reasons.append("runs on new release, but the example asserts, prints and returns nothing, "
                               "so equivalence with the old release cannot be checked")
            return chk

        old_vals = [o[1] for o in old_reference.observations]
        new_vals = [o[1] for o in res.observations]
        same_stdout = old_reference.stdout == res.stdout
        chk.behavior_matches_old = same_stdout and old_vals == new_vals
        cosmetic = None
        if not chk.behavior_matches_old:
            # The same standard the verdicts use: a scalar-repr or float-rounding difference
            # is the new release's formatting, not a change the repair introduced.
            from ..verdict import cosmetic_difference
            cosmetic = cosmetic_difference(old_reference, res)
            chk.behavior_matches_old = cosmetic is not None
        if not chk.behavior_matches_old:
            if not same_stdout:
                chk.reasons.append("printed output differs from the old release")
            if old_vals != new_vals:
                chk.reasons.append(f"observed values differ from the old release: {old_vals} vs {new_vals}")
            return chk
        chk.accepted = True
        chk.reasons.append("assertions unchanged, runs on new release, behaviour matches old release"
                           + (f" (up to {cosmetic})" if cosmetic else ""))
        return chk
