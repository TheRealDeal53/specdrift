"""Dumps the public API surface of an installed package as JSON.

Executed by the target environment's interpreter: standalone, Python 3.8 compatible.

usage: python apisurface.py <package> <out_file>

Each public object is recorded once under its canonical (shortest) public path, and
every other public path that reaches the same object is recorded as an alias, so
``tabula.table.Table`` and ``tabula.Table`` resolve to one symbol.
"""

import importlib
import inspect
import json
import pkgutil
import sys


def _public_modules(pkg_name):
    pkg = importlib.import_module(pkg_name)
    mods = [pkg]
    if hasattr(pkg, "__path__"):
        for info in pkgutil.walk_packages(pkg.__path__, prefix=pkg_name + "."):
            if any(part.startswith("_") for part in info.name.split(".")):
                continue
            try:
                mods.append(importlib.import_module(info.name))
            except Exception:  # optional submodules with missing extras
                continue
    return mods


def _public_names(mod, pkg_name):
    if hasattr(mod, "__all__"):
        return list(mod.__all__)
    names = []
    for name, obj in vars(mod).items():
        if name.startswith("_"):
            continue
        owner = getattr(obj, "__module__", None) or ""
        if owner == pkg_name or owner.startswith(pkg_name + "."):
            names.append(name)
    return names


def _first_paragraph(obj):
    doc = inspect.getdoc(obj) or ""
    return doc.split("\n\n")[0].strip()


def main(pkg_name, out_file):
    found = {}   # id(obj) -> {"paths": [...], "obj": obj, "kind": str, "owner": cls or None}

    def visit(path, obj, kind, owner=None):
        entry = found.setdefault(id(obj), {"paths": [], "obj": obj, "kind": kind, "owner": owner})
        if path not in entry["paths"]:
            entry["paths"].append(path)

    for mod in _public_modules(pkg_name):
        for name in _public_names(mod, pkg_name):
            if not hasattr(mod, name):
                continue
            obj = getattr(mod, name)
            path = mod.__name__ + "." + name
            if inspect.isclass(obj):
                visit(path, obj, "class")
            elif inspect.isroutine(obj):
                visit(path, obj, "function")
            elif inspect.ismodule(obj):
                continue
            else:
                visit(path, obj, "attribute")

    def canonical(entry):
        return sorted(entry["paths"], key=lambda p: (p.count("."), len(p), p))[0]

    # Methods are discovered after classes have canonical names.
    for entry in list(found.values()):
        if entry["kind"] != "class":
            continue
        cls = entry["obj"]
        for attr, raw in vars(cls).items():
            if attr.startswith("_"):
                continue
            member = getattr(cls, attr, None)
            if isinstance(raw, property):
                kind = "property"
                member = raw
            elif inspect.isroutine(member):
                kind = "method"
            else:
                continue
            key = (id(cls), attr)
            found[key] = {"paths": [], "obj": member, "kind": kind, "owner": entry, "attr": attr}

    class_names = {}
    for entry in found.values():
        if entry["kind"] == "class":
            class_names[entry["obj"]] = canonical(entry)

    def fmt_annotation(ann, context_obj):
        if ann is inspect.Signature.empty or ann is inspect.Parameter.empty:
            return None
        if isinstance(ann, str):
            glb = getattr(context_obj, "__globals__", None) or {}
            target = glb.get(ann)
            if target is None:
                mod = sys.modules.get(getattr(context_obj, "__module__", "") or "")
                target = getattr(mod, ann, None) if mod else None
            if target in class_names:
                return class_names[target]
            return ann
        if ann in class_names:
            return class_names[ann]
        return getattr(ann, "__qualname__", None) or repr(ann)

    symbols = []
    for entry in found.values():
        obj = entry["obj"]
        if entry["kind"] in ("method", "property"):
            qual = class_names[entry["owner"]["obj"]] + "." + entry["attr"]
            aliases = []
        else:
            qual = canonical(entry)
            aliases = [p for p in entry["paths"] if p != qual]
        rec = {
            "qualname": qual,
            "kind": entry["kind"],
            "aliases": aliases,
            "doc": _first_paragraph(obj),
            "signature": None,
            "params": [],
            "returns": None,
            "deprecated": "deprecated" in (inspect.getdoc(obj) or "").lower()
            or hasattr(obj, "__deprecated__"),
        }
        target = obj.fget if entry["kind"] == "property" else obj
        if entry["kind"] == "class":
            target = obj.__init__ if "__init__" in vars(obj) else None
        if target is not None and callable(target):
            try:
                sig = inspect.signature(target)
            except (TypeError, ValueError):
                sig = None
            if sig is not None:
                rec["signature"] = str(sig)
                for p in sig.parameters.values():
                    if p.name in ("self", "cls"):
                        continue
                    rec["params"].append({
                        "name": p.name,
                        "kind": p.kind.name,
                        "default": None if p.default is inspect.Parameter.empty else repr(p.default),
                        "has_default": p.default is not inspect.Parameter.empty,
                        "annotation": fmt_annotation(p.annotation, target),
                    })
                rec["returns"] = fmt_annotation(sig.return_annotation, target)
        if entry["kind"] == "class":
            rec["returns"] = qual
        symbols.append(rec)

    version = getattr(sys.modules.get(pkg_name), "__version__", None)
    symbols.sort(key=lambda r: r["qualname"])
    with open(out_file, "w", encoding="utf-8") as fh:
        json.dump({"package": pkg_name, "version": version, "python": sys.version.split()[0],
                   "symbols": symbols}, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
