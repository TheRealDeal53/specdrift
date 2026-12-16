"""Discover runnable examples in documentation.

Supported sources:
  * Markdown fenced blocks tagged ``python``, ``py`` or ``pycon``. Blocks written as an
    interactive session (``>>>`` prompts) are converted to code plus expected outputs,
    following doctest's conventions.
  * Standalone ``.py`` files, each treated as one example.

A block preceded by ``<!-- specdrift: skip -->`` is ignored.
"""

from __future__ import annotations

import re
from pathlib import Path

from .models import Example

_FENCE = re.compile(r"^(\s*)(```|~~~)\s*([\w+-]*)\s*$")
_HEADING = re.compile(r"^#{1,6}\s+(.*)$")
_PY_LANGS = {"python", "py", "python3", "pycon"}
_SKIP_MARK = "<!-- specdrift: skip -->"


def extract_examples(paths: list[Path], root: Path | None = None) -> list[Example]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(x for x in p.rglob("*") if x.suffix in (".md", ".py") and x.is_file()))
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(f"docs path not found: {p}")
    examples: list[Example] = []
    for f in files:
        rel = _relative(f, root or (paths[0] if paths and paths[0].is_dir() else f.parent))
        text = f.read_text(encoding="utf-8")
        if f.suffix == ".py":
            examples.append(Example(id=f"{rel}#L1", source=rel, line=1, code=text, heading=f.stem))
        else:
            examples.extend(extract_markdown(text, rel))
    return examples


def _relative(f: Path, root: Path) -> str:
    try:
        return f.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return f.name


def extract_markdown(text: str, source: str) -> list[Example]:
    lines = text.splitlines()
    out: list[Example] = []
    heading = ""
    prose: list[str] = []
    skip_next = False
    i = 0
    while i < len(lines):
        line = lines[i]
        m_head = _HEADING.match(line)
        m_fence = _FENCE.match(line)
        if m_head:
            heading = m_head.group(1).strip()
            prose = []
        elif line.strip() == _SKIP_MARK:
            skip_next = True
        elif m_fence:
            indent, fence, lang = m_fence.groups()
            start = i
            body: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(fence):
                body.append(lines[i][len(indent):] if lines[i].startswith(indent) else lines[i])
                i += 1
            if lang.lower() in _PY_LANGS and not skip_next and any(b.strip() for b in body):
                out.append(_make_example(body, source, start + 1, heading, " ".join(prose).strip()))
            skip_next = False
            prose = []
        elif line.lstrip().startswith(">>>"):
            # An interactive session written straight into the prose (no fence): it runs
            # until the first blank line, like doctest's own parser.
            start = i
            body = []
            while i < len(lines) and lines[i].strip():
                body.append(lines[i])
                i += 1
            if not skip_next:
                out.append(_make_example(body, source, start + 1, heading, " ".join(prose).strip()))
            skip_next = False
            prose = []
            continue
        elif line.strip():
            prose.append(line.strip())
        i += 1
    return out


def _make_example(body: list[str], source: str, line: int, heading: str, context: str) -> Example:
    ex_id = f"{source}#L{line}"
    if any(b.lstrip().startswith(">>>") for b in body):
        code, expected = doctest_to_code(body)
        return Example(ex_id, source, line, code, heading, context, "doctest", expected)
    return Example(ex_id, source, line, "\n".join(body).rstrip() + "\n", heading, context)


def doctest_to_code(body: list[str]) -> tuple[str, tuple[tuple[int, str], ...]]:
    """Turn an interactive transcript into code and (statement line, expected output) pairs."""
    code: list[str] = []
    expected: list[tuple[int, str]] = []
    pending_line: int | None = None
    pending_out: list[str] = []

    def flush() -> None:
        nonlocal pending_out
        if pending_line is not None and pending_out:
            expected.append((pending_line, "\n".join(pending_out).rstrip()))
        pending_out = []

    for raw in body:
        s = raw.strip()
        if s.startswith(">>>"):
            flush()
            code.append(s[4:] if len(s) > 3 else "")
            pending_line = len(code)
        elif s.startswith("..."):
            code.append(s[4:] if len(s) > 3 else "")
        elif s:
            pending_out.append(s)
    flush()
    return "\n".join(code).rstrip() + "\n", tuple(expected)
