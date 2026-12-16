"""Runs ONE documentation example inside a target environment.

This file is executed by the target environment's interpreter (which may be an older
Python than the engine), so it must stay standalone and Python 3.8 compatible.

usage: python harness.py <code_file> <result_file> [--allow-network]

Top-level expression statements are recorded REPL-style as observations, so a release
that silently changes a returned value is detectable even when nothing is printed.
"""

import ast
import json
import re
import sys
import time

_HARNESS_START = time.time()  # wall clock, compared with the parent's spawn time

_ADDR = re.compile(r"0x[0-9a-fA-F]{6,}")
_PREFIXES = None


def _normalize(text):
    """Strip details that differ between environments but not between behaviours:
    object addresses, and absolute paths of the interpreter, site-packages and sources."""
    global _PREFIXES
    if _PREFIXES is None:
        import os
        cands = set(p for p in sys.path if p and len(p) > 1)
        cands.update([sys.prefix, sys.base_prefix, os.getcwd()])
        _PREFIXES = sorted((c for c in cands if c and c != "/"), key=len, reverse=True)
    text = _ADDR.sub("0x?", text)
    for p in _PREFIXES:
        text = text.replace(p, "<env>")
    return text


def _block_network():
    import socket

    def denied(*_a, **_k):
        raise PermissionError("network access disabled by the SpecDrift sandbox")

    socket.socket.connect = denied
    socket.socket.connect_ex = denied
    socket.create_connection = denied
    socket.getaddrinfo = denied


def _instrument(tree):
    body = []
    for node in tree.body:
        if isinstance(node, ast.Expr):
            call = ast.Call(
                func=ast.Name(id="__sd_observe__", ctx=ast.Load()),
                args=[ast.Constant(value=node.lineno), node.value],
                keywords=[],
            )
            node = ast.copy_location(ast.Expr(value=call), node)
        body.append(node)
    tree.body = body
    return ast.fix_missing_locations(tree)


def main(argv):
    code_path, result_path = argv[1], argv[2]
    allow_network = "--allow-network" in argv[3:]
    with open(code_path, encoding="utf-8") as fh:
        source = fh.read()
    result = {"status": "ok", "exc_type": None, "exc_message": None, "exc_line": None, "observations": []}
    observations = result["observations"]

    def observe(line, value):
        if value is not None:
            try:
                text = repr(value)
            except Exception as exc:  # a broken __repr__ is itself an observable behaviour
                text = "<repr failed: %s>" % type(exc).__name__
            observations.append([line, _normalize(text)])
        return value

    if not allow_network:
        _block_network()
    # Time spent inside top-level imports (the library itself), separate from running the example.
    import builtins
    real_import = builtins.__import__
    import_s = [0.0, 0]

    def timed_import(*a, **k):
        import_s[1] += 1
        t0 = time.perf_counter()
        try:
            return real_import(*a, **k)
        finally:
            import_s[1] -= 1
            if import_s[1] == 0:
                import_s[0] += time.perf_counter() - t0

    builtins.__import__ = timed_import
    exec_started = time.time()
    start = time.perf_counter()
    try:
        tree = _instrument(ast.parse(source, filename="<example>"))
        code = compile(tree, "<example>", "exec")
        exec(code, {"__name__": "__main__", "__sd_observe__": observe})
    except SystemExit as exc:
        if exc.code not in (None, 0):
            result.update(status="error", exc_type="SystemExit", exc_message=str(exc.code))
    except BaseException as exc:  # noqa: BLE001 - every failure is data here
        tb = exc.__traceback__
        line = getattr(exc, "lineno", None) if isinstance(exc, SyntaxError) else None
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == "<example>":
                line = tb.tb_lineno
            tb = tb.tb_next
        result.update(
            status="error",
            exc_type=type(exc).__name__,
            exc_message=_normalize(str(exc))[:2000],
            exc_line=line,
        )
    result["duration_s"] = time.perf_counter() - start
    builtins.__import__ = real_import
    result["timing"] = {"harness_start": _HARNESS_START, "exec_start": exec_started,
                        "import_s": import_s[0], "exec_s": result["duration_s"]}
    sys.stdout.flush()
    sys.stderr.flush()
    with open(result_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh)


if __name__ == "__main__":
    main(sys.argv)
