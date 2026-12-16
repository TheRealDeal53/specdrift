"""Export the real scan results for the public site: site/public/data/<library>.json.

    engine/.venv/bin/python site/build_data.py
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from specdrift.config import SuiteConfig
from specdrift.pipeline import Pipeline

LIBS = {"numpy": ("numpy 1.26.4", "numpy 2.0.2", "np"), "pandas": ("pandas 2.3.3", "pandas 3.0", "pd"),
        "networkx": ("networkx 2.8.8", "networkx 3.0", "nx")}
CAP = 700


def run(res):
    r = res[0] if res else {}
    obs = "\n".join(str(o[1]) for o in (r.get("observations") or []))
    out = ((r.get("stdout") or "") + ("\n" if r.get("stdout") and obs else "") + obs).strip()
    err = f"{r.get('exc_type')}: {r.get('exc_message')}" if r.get("exc_type") else ""
    return {"s": r.get("status", ""), "out": out[:CAP], "err": err[:CAP]}


for lib, (old, new, alias) in LIBS.items():
    report = json.loads((ROOT / "eval" / lib / "report.json").read_text())
    p = Pipeline(SuiteConfig.load(ROOT / "eval" / lib / "suite.toml")).prepare()
    new_names = set()
    for s in p.surfaces["new"]["symbols"]:
        new_names.add(s["qualname"]); new_names.update(s.get("aliases", []))
    changes = []
    for c in report["api_changes"]:
        if c["kind"] in ("ADDED", "DOC_CHANGED"):
            continue
        h = c.get("hints") or {}
        row = {"s": c["symbol"], "k": c["kind"], "d": c["detail"]}
        if h.get("renamed_to") or h.get("replaced_by"):
            row["to"] = h.get("renamed_to") or h.get("replaced_by")
        if c["kind"] == "REMOVED":
            row["al"] = [a for a in (c.get("old") or {}).get("aliases", []) if a not in new_names]
        if c["kind"] == "SIGNATURE_CHANGED":
            op = {x["name"] for x in (c.get("old") or {}).get("params", [])}
            np_ = {x["name"] for x in (c.get("new") or {}).get("params", [])}
            gone = sorted(op - np_ - {"self", "args", "kwargs"})
            if not gone:
                continue          # only added parameters: cannot break a caller
            row["rp"] = gone
            if h.get("param_renames"):
                row["pr"] = h["param_renames"]
        changes.append(row)
    # Alternate public names that disappeared while the object itself survived (np.float_ -> numpy.float64).
    have = {c["s"] for c in changes} | {a for c in changes for a in c.get("al", [])}
    for sym in p.surfaces["old"]["symbols"]:
        if sym["qualname"] not in new_names:
            continue
        for a in sym.get("aliases", []):
            parts = a.split(".")
            if a in new_names or a in have or any(x.startswith("_") for x in parts) or len(parts) > 3:
                continue
            changes.append({"s": a, "k": "REMOVED", "d": f"{a} was removed; it was another name for {sym['qualname']}", "to": sym["qualname"]})
            have.add(a)
    repairs = {x["example_id"]: x["accepted"]["diff"] for x in report["repairs"] if x["status"] == "PENDING_REVIEW"}
    code = {e.id: (e.code, e.heading) for e in p.examples}
    ex = []
    for v in report["verdicts"]:
        c, h = code.get(v["example_id"], ("", ""))
        ex.append({"id": v["example_id"], "h": h, "code": c, "v": v["kind"], "r": v["reason"][:300],
                   "o": run(v.get("old")), "n": run(v.get("new")), **({"fix": repairs[v["example_id"]]} if v["example_id"] in repairs else {})})
    out = {"lib": lib, "old": old, "new": new, "alias": alias, "changes": changes, "examples": ex}
    path = ROOT / "site" / "public" / "data" / f"{lib}.json"
    path.write_text(json.dumps(out, separators=(",", ":")))
    print(lib, len(ex), "examples", len(changes), "changes", round(path.stat().st_size / 1e6, 2), "MB")
