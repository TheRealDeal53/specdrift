"""Build a documentation corpus from a released package's own docstring examples.

The examples are the ones upstream wrote and shipped in the *old* release. Each docstring
becomes one example (doctest runs a docstring's statements in one namespace), written into
Markdown grouped by module, so the normal extractor reads them like any other docs.

Suite TOML:

    [corpus]
    prelude = ["import numpy as np"]   # names upstream's doctest config injects
    max_docstrings = 0                 # 0 = all
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .pipeline import Pipeline
from .sandbox import DOCCORPUS


def _fence_lines(prelude: list[str], examples: list[dict]) -> list[str]:
    lines = [f">>> {p}" for p in prelude]
    for ex in examples:
        if ex["skip"]:
            continue
        src = ex["source"].rstrip("\n").split("\n")
        lines.append(f">>> {src[0]}")
        lines += [f"... {s}" for s in src[1:]]
        for w in ex["want"].rstrip("\n").split("\n") if ex["want"] else []:
            w = "" if w.strip() == "<BLANKLINE>" else w
            if w.lstrip().startswith(("```", "~~~", ">>>", "...")):
                w = " " + w   # keep output from being read as a fence or a prompt
            lines.append(w)
    return lines


def build_corpus(pipe: Pipeline, out_dir: Path | None = None) -> dict:
    cfg = pipe.cfg
    corpus_cfg = cfg.raw.get("corpus", {})
    prelude = list(corpus_cfg.get("prelude", []))
    limit = int(corpus_cfg.get("max_docstrings", 0))
    out_dir = Path(out_dir or cfg.docs[0])
    env = pipe.envs.get(cfg.old)
    code, _, err, work = pipe.sandbox.run_script(env, DOCCORPUS, [cfg.library, "corpus.json"],
                                                 label=f"doccorpus:{cfg.library}")
    if code != 0:
        raise RuntimeError(f"docstring collection failed: {err.strip().splitlines()[-1:]}")
    data = json.loads((work / "corpus.json").read_text())
    shutil.rmtree(work, ignore_errors=True)
    docstrings = data["docstrings"][:limit] if limit else data["docstrings"]

    by_module: dict[str, list[dict]] = {}
    for d in docstrings:
        by_module.setdefault(d["module"], []).append(d)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    statements = 0
    for module, items in sorted(by_module.items()):
        md = [f"# {module}", "", f"Docstring examples shipped in {cfg.library} {data.get('version')}.", ""]
        for d in items:
            md += [f"## {d['qualname']}", "", "```python", *_fence_lines(prelude, d["examples"]), "```", ""]
            statements += sum(1 for e in d["examples"] if not e["skip"])
        (out_dir / f"{module}.md").write_text("\n".join(md), encoding="utf-8")
    summary = {"library": cfg.library, "version": data.get("version"), "modules": len(by_module),
               "docstrings": len(docstrings), "statements": statements}
    (out_dir.parent / "corpus.json").write_text(json.dumps(summary, indent=1))
    return summary
