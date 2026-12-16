"""Collects the interactive examples (``>>>``) from an installed package's docstrings.

Executed by the target environment's interpreter: standalone, Python 3.8 compatible.

usage: python doccorpus.py <package> <out_file>

Walks the same public surface as apisurface.py (public modules, their public names, and
the public methods/properties of public classes). Each object is collected once, under its
shortest public path. Examples are parsed with the standard library's doctest parser, so
continuation lines, expected output and ``# doctest: +SKIP`` behave as they do in doctest.
"""

import doctest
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
            parts = info.name.split(".")
            if any(p.startswith("_") for p in parts) or "tests" in parts or "testing" in parts:
                continue
            try:
                mods.append(importlib.import_module(info.name))
            except Exception:
                continue
    return mods


def _names(mod):
    if hasattr(mod, "__all__"):
        try:
            return [n for n in mod.__all__ if isinstance(n, str)]
        except Exception:
            return []
    return [n for n in vars(mod) if not n.startswith("_")]


def main(pkg_name, out_file):
    seen = {}  # id(obj) -> [paths]
    objs = {}

    def visit(path, obj):
        if id(obj) not in seen:
            seen[id(obj)] = []
            objs[id(obj)] = obj
        seen[id(obj)].append(path)

    for mod in _public_modules(pkg_name):
        visit(mod.__name__, mod)
        for name in _names(mod):
            obj = getattr(mod, name, None)
            if obj is None or inspect.ismodule(obj):
                continue
            owner = getattr(obj, "__module__", "") or ""
            # Only the package's own objects (numpy ufuncs report no __module__ of their own).
            if owner and not (owner == pkg_name or owner.startswith(pkg_name + ".")) and not inspect.isbuiltin(obj):
                if not type(obj).__name__ == "ufunc":
                    continue
            path = mod.__name__ + "." + name
            visit(path, obj)
            if inspect.isclass(obj):
                for attr, raw in list(vars(obj).items()):
                    if attr.startswith("_"):
                        continue
                    member = raw.fget if isinstance(raw, property) else getattr(obj, attr, None)
                    if member is None or not (inspect.isroutine(member) or isinstance(raw, property)):
                        continue
                    visit(path + "." + attr, member)

    parser = doctest.DocTestParser()
    out = []
    for key, paths in seen.items():
        obj = objs[key]
        doc = inspect.getdoc(obj) if not inspect.ismodule(obj) else (obj.__doc__ or "")
        if not doc or ">>>" not in doc:
            continue
        try:
            examples = parser.get_examples(doc)
        except ValueError:
            continue  # malformed docstring (e.g. inconsistent indentation)
        items = []
        for ex in examples:
            skip = bool(ex.options.get(doctest.SKIP))
            items.append({"source": ex.source, "want": ex.want, "skip": skip})
        if not any(not i["skip"] for i in items):
            continue
        qual = sorted(paths, key=lambda p: (p.count("."), len(p), p))[0]
        module = getattr(obj, "__module__", None) or (obj.__name__ if inspect.ismodule(obj) else pkg_name)
        if not isinstance(module, str):
            module = pkg_name
        out.append({"qualname": qual, "module": module, "examples": items})

    out.sort(key=lambda r: r["qualname"])
    version = getattr(sys.modules.get(pkg_name), "__version__", None)
    with open(out_file, "w", encoding="utf-8") as fh:
        json.dump({"package": pkg_name, "version": version, "docstrings": out}, fh)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
