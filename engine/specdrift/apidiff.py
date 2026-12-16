"""Compare two API surfaces and describe what changed, with machine-usable repair hints."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from difflib import SequenceMatcher
from typing import Any

REMOVED = "REMOVED"
ADDED = "ADDED"
SIGNATURE_CHANGED = "SIGNATURE_CHANGED"
RETURN_CHANGED = "RETURN_CHANGED"
KIND_CHANGED = "KIND_CHANGED"
DEPRECATED = "DEPRECATED"
DOC_CHANGED = "DOC_CHANGED"

RENAME_THRESHOLD = 0.6
RENAME_MIN_NAME = 0.5
REPLACEMENT_NAME_THRESHOLD = 0.7


@dataclass
class ApiChange:
    symbol: str
    kind: str
    detail: str
    old: dict | None = None
    new: dict | None = None
    hints: dict[str, Any] = field(default_factory=dict)

    @property
    def breaking(self) -> bool:
        return self.kind in (REMOVED, SIGNATURE_CHANGED, KIND_CHANGED, RETURN_CHANGED)

    def to_dict(self) -> dict:
        return asdict(self)

    def query_text(self) -> str:
        """Text used by retrieval rankers to describe this change."""
        parts = [self.symbol, self.symbol.replace(".", " "), self.kind.lower().replace("_", " "), self.detail]
        for side in (self.old, self.new):
            if side and side.get("doc"):
                parts.append(side["doc"])
        return " ".join(parts)


def _parent(q: str) -> str:
    return q.rsplit(".", 1)[0]


def _leaf(q: str) -> str:
    return q.rsplit(".", 1)[-1]


def _param_sig(sym: dict) -> list[tuple]:
    return [(p["name"], p["kind"], p["has_default"]) for p in sym.get("params", [])]


def _tokens(text: str) -> set[str]:
    return {t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(t) > 2}


def rename_score(old: dict, new: dict) -> float:
    if old["kind"] != new["kind"] or _parent(old["qualname"]) != _parent(new["qualname"]):
        return 0.0
    lo, ln = _leaf(old["qualname"]), _leaf(new["qualname"])
    name = 1.0 if lo.lower() == ln.lower() else SequenceMatcher(None, lo, ln).ratio()   # NaN -> nan
    if name < RENAME_MIN_NAME:
        return 0.0   # matching parameters alone (e.g. two parameterless classes) is no evidence
    po, pn = _param_sig(old), _param_sig(new)
    to, tn = _tokens(old.get("doc", "")), _tokens(new.get("doc", ""))
    doc = len(to & tn) / len(to | tn) if (to | tn) else 0.0
    if not po and not pn:
        return 0.5 * name + 0.5 * doc
    params = 1.0 if po == pn else SequenceMatcher(None, po, pn).ratio()
    return 0.6 * params + 0.2 * doc + 0.2 * name


def _is_test_module(q: str) -> bool:
    return any(p in ("tests", "testing", "conftest") or p.startswith("test_") for p in q.split("."))


def moved_to(old_sym: dict, old: dict[str, dict], new: dict[str, dict]) -> str | None:
    """The same public module-level name, same kind, now living in another module of the
    package where it did not exist before (numpy.RankWarning -> numpy.exceptions.RankWarning).
    Methods are left out: a method of the same name on another class is not a move."""
    if _parent(old_sym["qualname"]) in old:
        return None
    leaf, root = _leaf(old_sym["qualname"]), old_sym["qualname"].split(".", 1)[0]
    cands = [q for q, s in new.items() if q not in old and _parent(q) not in new
             and _leaf(q) == leaf and q.split(".", 1)[0] == root
             and s["kind"] == old_sym["kind"] and not _is_test_module(q)
             and not any(part.startswith("_") for part in q.split("."))]
    return min(cands, key=lambda q: (q.count("."), q)) if cands else None


def _compatible_params(old: dict, new: dict) -> bool:
    """`new` accepts every call `old` accepted: same leading parameters, extras all optional."""
    po, pn = old.get("params", []), new.get("params", [])
    if len(pn) < len(po):
        return False
    for a, b in zip(po, pn):
        if (a["name"], a["kind"], a["has_default"]) != (b["name"], b["kind"], b["has_default"]):
            return False
    return all(p["has_default"] or p["kind"] in ("VAR_POSITIONAL", "VAR_KEYWORD") for p in pn[len(po):])


def replacement_for(old_sym: dict, survivors: list[dict]) -> tuple[str, float] | None:
    """A function that existed in both releases and could stand in for a removed one
    (``to_numpy_matrix`` -> ``to_numpy_array``): same module, call-compatible parameters,
    similar name. Only a hint: the verifier decides whether it actually works."""
    best: tuple[str, float] | None = None
    for s in survivors:
        if s["kind"] != old_sym["kind"] or _parent(s["qualname"]) != _parent(old_sym["qualname"]):
            continue
        if not _compatible_params(old_sym, s):
            continue
        name = SequenceMatcher(None, _leaf(old_sym["qualname"]), _leaf(s["qualname"])).ratio()
        if name >= REPLACEMENT_NAME_THRESHOLD and (best is None or name > best[1]):
            best = (s["qualname"], name)
    return best


def _param_renames(old: dict, new: dict) -> dict[str, str]:
    """Same position + same kind + same defaultness, different name => likely rename."""
    old_names = {p["name"] for p in old["params"]}
    new_names = {p["name"] for p in new["params"]}
    renames: dict[str, str] = {}
    for po, pn in zip(old["params"], new["params"]):
        if (po["name"] != pn["name"] and po["name"] not in new_names and pn["name"] not in old_names
                and po["kind"] == pn["kind"] and po["default"] == pn["default"]):
            renames[po["name"]] = pn["name"]
    return renames


def diff_surfaces(old_surface: dict, new_surface: dict) -> list[ApiChange]:
    old = {s["qualname"]: s for s in old_surface["symbols"]}
    new = {s["qualname"]: s for s in new_surface["symbols"]}
    changes: list[ApiChange] = []
    removed = [q for q in old if q not in new]
    added = [q for q in new if q not in old]

    survivors_by_parent: dict[str, list[dict]] = {}
    for q in set(old) & set(new):
        survivors_by_parent.setdefault(_parent(q), []).append(new[q])

    claimed: set[str] = set()
    for q in removed:
        best, best_score = None, 0.0
        for a in added:
            if a in claimed:
                continue
            s = rename_score(old[q], new[a])
            if s > best_score:
                best, best_score = a, s
        hints: dict[str, Any] = {}
        detail = f"{old[q]['kind']} {q} was removed"
        moved = moved_to(old[q], old, new)
        if moved:
            hints = {"renamed_to": moved, "rename_confidence": 0.95, "moved": True}
            detail += f"; moved to {moved}"
        elif best is not None and best_score >= RENAME_THRESHOLD:
            claimed.add(best)
            hints = {"renamed_to": best, "rename_confidence": round(best_score, 3)}
            detail += f"; likely renamed to {best}"
        elif old[q]["kind"] in ("function", "method", "class"):
            survivors = survivors_by_parent.get(_parent(q), [])
            rep = replacement_for(old[q], survivors)
            if rep:
                hints = {"replaced_by": rep[0], "replacement_confidence": round(rep[1], 3)}
                detail += f"; {rep[0]} takes the same arguments and may replace it"
        changes.append(ApiChange(q, REMOVED, detail, old=old[q], hints=hints))

    for q in added:
        changes.append(ApiChange(q, ADDED, f"{new[q]['kind']} {q} was added", new=new[q]))

    for q in sorted(set(old) & set(new)):
        o, n = old[q], new[q]
        if o["kind"] != n["kind"]:
            changes.append(ApiChange(q, KIND_CHANGED, f"{q} changed from {o['kind']} to {n['kind']}", o, n))
            continue
        if [(p["name"], p["kind"], p["default"]) for p in o["params"]] != \
                [(p["name"], p["kind"], p["default"]) for p in n["params"]]:
            renames = _param_renames(o, n)
            removed_p = [p["name"] for p in o["params"] if p["name"] not in {x["name"] for x in n["params"]}]
            added_p = [p["name"] for p in n["params"] if p["name"] not in {x["name"] for x in o["params"]}]
            bits = []
            if renames:
                bits.append("renamed " + ", ".join(f"{a}->{b}" for a, b in renames.items()))
            gone = [p for p in removed_p if p not in renames]
            new_only = [p for p in added_p if p not in renames.values()]
            if gone:
                bits.append("removed " + ", ".join(gone))
            if new_only:
                bits.append("added " + ", ".join(new_only))
            if not bits:
                bits.append("parameter defaults or kinds changed")
            changes.append(ApiChange(q, SIGNATURE_CHANGED, f"{q} parameters: " + "; ".join(bits), o, n,
                                     {"param_renames": renames} if renames else {}))
        elif o.get("returns") != n.get("returns"):
            changes.append(ApiChange(q, RETURN_CHANGED,
                                     f"{q} return type {o.get('returns')} -> {n.get('returns')}", o, n))
        if n.get("deprecated") and not o.get("deprecated"):
            changes.append(ApiChange(q, DEPRECATED, f"{q} is now deprecated: {n.get('doc', '')}", o, n))
        elif o.get("doc") != n.get("doc"):
            # Docstring edits often announce behaviour changes that signatures cannot show.
            changes.append(ApiChange(q, DOC_CHANGED, f"{q} documentation changed", o, n))
    return changes
