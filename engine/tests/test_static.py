"""Fast tests: no subprocesses, no virtualenvs."""

from __future__ import annotations

from specdrift.apidiff import REMOVED, SIGNATURE_CHANGED, diff_surfaces
from specdrift.evaluate import ndcg_at_k, recall_at_budget, time_to_recall
from specdrift.extract import doctest_to_code, extract_examples, extract_markdown
from specdrift.models import Example, ExecResult, VerdictKind
from specdrift.ranking.rankers import HybridRanker, Ranked
from specdrift.ranking.text import BM25, HashingEncoder, cosine, tokenize
from specdrift.repair.rules import RuleProposer
from specdrift.repair.verifier import assertion_signature
from specdrift.store import Store, execution_key
from specdrift.symbols import ApiIndex, SymbolGraph, SymbolResolver
from specdrift.verdict import classify

from .conftest import FIXTURES

INDEX = ApiIndex(
    packages=["tabula"],
    aliases={"tabula.table.Table": "tabula.Table", "tabula.io.load_csv": "tabula.load_csv"},
    returns={"tabula.load_csv": "tabula.Table", "tabula.Table.sort": "tabula.Table",
             "tabula.Table.from_records": "tabula.Table", "tabula.Table": "tabula.Table"},
    classes=["tabula.Table"],
)


def ex(code: str, eid: str = "doc.md#L1") -> Example:
    return Example(eid, "doc.md", 1, code)


def sym(q, kind="function", params=(), doc="", returns=None):
    return {"qualname": q, "kind": kind, "aliases": [], "doc": doc, "returns": returns, "deprecated": False,
            "signature": None,
            "params": [{"name": n, "kind": "POSITIONAL_OR_KEYWORD", "default": d, "has_default": d is not None,
                        "annotation": None} for n, d in params]}


# -- extraction ------------------------------------------------------------------------

def test_extracts_all_fixture_examples_with_context():
    exs = extract_examples([FIXTURES / "docs" / "tabula"])
    assert len(exs) == 18
    load = next(e for e in exs if e.id == "getting-started.md#L21")
    assert load.heading == "Loading CSV text"
    assert "load_csv" in load.context


def test_skip_marker_and_non_python_fences_are_ignored():
    md = "# T\n\n```bash\nls\n```\n\n<!-- specdrift: skip -->\n```python\nboom()\n```\n\n```py\nx = 1\n```\n"
    exs = extract_markdown(md, "t.md")
    assert [e.code for e in exs] == ["x = 1\n"]


def test_doctest_transcript_becomes_code_and_expectations():
    code, expected = doctest_to_code([">>> x = [1,", "...      2]", ">>> x", "[1, 2]", ">>> len(x)", "2"])
    assert code == "x = [1,\n     2]\nx\nlen(x)\n"
    assert expected == ((3, "[1, 2]"), (4, "2"))


# -- symbol resolution -----------------------------------------------------------------

def test_resolves_aliases_and_propagates_types():
    r = SymbolResolver(INDEX).resolve(ex(
        "import tabula as tb\nfrom tabula import Table as T\n"
        "t = tb.load_csv('a\\n1')\ns = t.sort(by='a')\nT([]).head(2)\ns.column('a')\n"))
    assert {"tabula.load_csv", "tabula.Table.sort", "tabula.Table.head", "tabula.Table.column"} <= r.symbols
    sort = next(u for u in r.uses if u.qualname == "tabula.Table.sort" and u.kind == "call")
    assert sort.keywords == ("by",)


def test_canonicalises_submodule_paths_and_ignores_other_packages():
    r = SymbolResolver(INDEX).resolve(ex("import json\nfrom tabula.table import Table\nTable([]).sort('x')\n"
                                         "json.dumps({})\n"))
    assert "tabula.Table.sort" in r.symbols
    assert not any(s.startswith("json") for s in r.symbols)
    assert r.imports == {"json", "tabula"}


def test_unparseable_snippet_falls_back_to_text_matching():
    r = SymbolResolver(INDEX).resolve(ex("tabula.load_csv(...\n"))
    assert not r.parse_ok and "tabula.load_csv" in r.symbols


def test_graph_matches_direct_member_and_owner_relations():
    g = SymbolGraph()
    res = SymbolResolver(INDEX)
    g.add(res.resolve(ex("import tabula\ntabula.Table([]).sort('a')\n", "a")))
    g.add(res.resolve(ex("import tabula\ntabula.Table([])\n", "b")))
    g.add(res.resolve(ex("x = 1\n", "c")))
    affected = g.affected(["tabula.Table.sort"])
    assert {m.weight for m in affected["a"]} == {1.0, 0.25}
    assert [m.weight for m in affected["b"]] == [0.25]
    assert "c" not in affected


# -- API diff ----------------------------------------------------------------------------

def test_diff_detects_rename_and_keyword_renames():
    old = {"package": "p", "symbols": [
        sym("p.load_csv", params=[("text", None), ("sep", "','")], doc="Parse CSV text."),
        sym("p.T.sort", "method", params=[("by", None), ("reverse", "False")]),
        sym("p.T.append", "method", params=[("row", None)])]}
    new = {"package": "p", "symbols": [
        sym("p.read_csv", params=[("text", None), ("sep", "','")], doc="Parse CSV text."),
        sym("p.T.sort", "method", params=[("key", None), ("descending", "False")]),
        sym("p.concat", params=[("tables", None)])]}
    changes = {(c.symbol, c.kind): c for c in diff_surfaces(old, new)}
    assert changes[("p.load_csv", REMOVED)].hints["renamed_to"] == "p.read_csv"
    assert "renamed_to" not in changes[("p.T.append", REMOVED)].hints   # different parent: not a rename
    assert changes[("p.T.sort", SIGNATURE_CHANGED)].hints["param_renames"] == {"by": "key", "reverse": "descending"}


# -- verdicts ----------------------------------------------------------------------------

def ok(*values, stdout=""):
    return ExecResult("ok", 0.1, stdout, observations=[[i + 1, v] for i, v in enumerate(values)])


def err(exc_type="AttributeError", msg="boom"):
    return ExecResult("error", 0.1, exc_type=exc_type, exc_message=msg, exc_line=2)


def test_classification_covers_every_kind():
    e = ex("x")
    assert classify(e, [ok("1")], [ok("1")]).kind is VerdictKind.PASS
    assert classify(e, [ok("1")], [err()]).kind is VerdictKind.BROKEN
    assert classify(e, [ok("1")], [ok("2")]).kind is VerdictKind.BEHAVIOR_CHANGE
    assert classify(e, [ok("1"), ok("9")], [ok("1"), ok("1")]).kind is VerdictKind.FLAKY
    assert classify(e, [err("ModuleNotFoundError")], [err("ModuleNotFoundError")]).kind is VerdictKind.ENV_FAILURE
    assert classify(e, [err("ValueError")], [err("ValueError")]).kind is VerdictKind.PREEXISTING_FAILURE
    assert classify(e, [err("ValueError")], [ok()]).kind is VerdictKind.FIXED
    assert classify(e, [ExecResult("timeout", 20)], [ok()]).kind is VerdictKind.TIMEOUT


def test_flakiness_is_checked_before_comparing_releases():
    # Different values old vs new would look like a behaviour change; the old side is itself unstable.
    v = classify(ex("x"), [ok("a"), ok("b")], [ok("c"), ok("c")])
    assert v.kind is VerdictKind.FLAKY and "old release" in v.reason


def test_doctest_expectation_mismatch_is_flagged():
    e = Example("d#L1", "d", 1, "x\n", style="doctest", expected=((1, "[1, 2]"),))
    assert classify(e, [ok("[1, 3]")], [ok("[1, 3]")]).doc_mismatch


# -- ranking & metrics --------------------------------------------------------------------

def test_tokenizer_splits_identifiers():
    assert {"load_csv", "load", "csv", "table", "sort"} <= set(tokenize("tabula.load_csv(); Table.sort"))


def test_bm25_prefers_matching_document():
    bm = BM25([tokenize("sort rows by column"), tokenize("compute the mean"), tokenize("plot a chart")])
    scores = bm.score(tokenize("mean no longer rounds"))
    assert scores.index(max(scores)) == 1


def test_hashing_encoder_captures_subword_overlap():
    enc = HashingEncoder()
    a, b, c = enc.encode(["load_csv parses text", "read_csv parses text", "plot chart axes"])
    assert cosine(a, b) > cosine(a, c)


def test_rrf_ignores_zero_score_components():
    class Fixed:
        def __init__(self, name, order, scores):
            self.name, self._r = name, Ranked(order, scores)

        def rank(self, _):
            return self._r

    class Inp:
        examples = [ex("", "a"), ex("", "b"), ex("", "c")]

    h = HybridRanker([Fixed("x", ["b", "a", "c"], {"b": 2, "a": 1, "c": 0}),
                      Fixed("y", ["a", "c", "b"], {"a": 1, "c": 1, "b": 0})])
    r = h.rank(Inp())
    assert r.order[0] == "a" and r.scores["c"] > 0 and r.scores["b"] > 0


def test_metrics():
    rel = {"a": 1.0, "b": 0.0, "c": 1.0}
    assert ndcg_at_k(["a", "c", "b"], rel) == 1.0
    assert ndcg_at_k(["b", "a", "c"], rel) < 1.0
    cost = {"a": 1.0, "b": 5.0, "c": 1.0}
    assert recall_at_budget(["a", "c", "b"], cost, {"a", "c"}, 2.0)["recall"] == 1.0
    assert recall_at_budget(["b", "a", "c"], cost, {"a", "c"}, 2.0)["recall"] == 0.0
    assert time_to_recall(["a", "b", "c"], cost, {"a", "c"}) == 7.0


# -- repair (static parts) --------------------------------------------------------------

def _rules():
    from specdrift.apidiff import ApiChange
    return RuleProposer([
        ApiChange("tabula.load_csv", REMOVED, "", hints={"renamed_to": "tabula.read_csv"}),
        ApiChange("tabula.Table.sort", SIGNATURE_CHANGED, "",
                  hints={"param_renames": {"by": "key", "reverse": "descending"}}),
    ], INDEX)


def test_rule_repair_renames_attribute_import_and_keywords():
    code = ("import tabula\nfrom tabula import load_csv\nt = tabula.load_csv('a')\nu = load_csv('a')\n"
            "t.sort(by='a', reverse=True).column('a')\n")
    [cand] = _rules().propose(ex(code))
    assert cand["code"] == ("import tabula\nfrom tabula import read_csv\nt = tabula.read_csv('a')\n"
                            "u = read_csv('a')\nt.sort(key='a', descending=True).column('a')\n")


def test_rule_repair_keeps_local_alias_names():
    [cand] = _rules().propose(ex("from tabula import load_csv as lc\nlc('a')\n"))
    assert cand["code"] == "from tabula import read_csv as lc\nlc('a')\n"


def test_rule_repair_does_not_touch_unrelated_sort():
    assert _rules().propose(ex("xs = [3, 1]\nxs.sort(reverse=True)\n")) == []


def test_assertion_signature_ignores_formatting_but_not_meaning():
    assert assertion_signature("assert x == [0, 1]\n") == assertion_signature("assert x == [0,1]  # same\n")
    assert assertion_signature("assert x == [0, 1]\n") != assertion_signature("assert x == [0, 0]\n")


# -- evidence store ----------------------------------------------------------------------

def test_execution_keys_make_writes_idempotent():
    """Simulates a worker that saved a result, crashed before acknowledging, and was retried."""
    s = Store(":memory:")
    key = execution_key("lock", "content", "new", 0, "local:20:False")
    first = ExecResult("ok", 0.2, "out")
    retry = ExecResult("ok", 0.3, "out")
    assert s.put_execution(key, "ex", "new", 0, first) is True
    assert s.put_execution(key, "ex", "new", 0, retry) is False
    assert s.count_executions() == 1
    assert s.get_execution(key).duration_s == 0.2 and s.get_execution(key).cached
    s.start_run("r", "suite")
    s.put_verdict("r", {"example_id": "ex", "kind": "PASS"})
    s.put_verdict("r", {"example_id": "ex", "kind": "BROKEN"})
    assert [v["kind"] for v in s.verdicts("r")] == ["BROKEN"]


def _fn(q, params, doc=""):
    return {"qualname": q, "kind": "function", "doc": doc, "aliases": [], "signature": "", "returns": None,
            "deprecated": False,
            "params": [{"name": n, "kind": "POSITIONAL_OR_KEYWORD", "default": d, "has_default": d is not None,
                        "annotation": None} for n, d in params]}


def test_removed_function_points_at_a_call_compatible_survivor():
    old = {"symbols": [_fn("g.to_numpy_matrix", [("G", None), ("dtype", "None")]),
                       _fn("g.to_numpy_array", [("G", None), ("dtype", "None")]),
                       _fn("g.unrelated", [("G", None), ("dtype", "None")])]}
    new = {"symbols": [_fn("g.to_numpy_array", [("G", None), ("dtype", "None"), ("backend", "None")]),
                       _fn("g.unrelated", [("G", None), ("dtype", "None")])]}
    removed = next(c for c in diff_surfaces(old, new) if c.kind == REMOVED)
    assert removed.hints == {"replaced_by": "g.to_numpy_array", "replacement_confidence": removed.hints["replacement_confidence"]}
    # A survivor that needs a new required argument is not call-compatible.
    new_strict = {"symbols": [_fn("g.to_numpy_array", [("G", None), ("dtype", "None"), ("mode", None)])]}
    assert "replaced_by" not in next(c for c in diff_surfaces(old, new_strict) if c.kind == REMOVED).hints


def test_unfenced_interactive_sessions_are_examples():
    text = "# T\n\n```python\nx = 1\n```\n\nIn prose:\n\n>>> 1 + 1\n2\n>>> print('a')\na\n\nafter\n"
    ex = extract_markdown(text, "r.md")
    assert [e.style for e in ex] == ["block", "doctest"]
    assert ex[1].line == 9 and ex[1].expected and "after" not in ex[1].code


def test_pip_failures_are_summarised_without_colour_or_version_dumps():
    from specdrift.envs import EnvManager

    raw = ("\x1b[31mERROR: Ignored the following yanked versions: 2.6\x1b[0m\n"
           "\x1b[31mERROR: Could not find a version that satisfies the requirement nx==99 "
           "(from versions: " + ", ".join(f"1.{i}" for i in range(60)) + ")\x1b[0m\n"
           "\x1b[31mERROR: No matching distribution found for nx==99\x1b[0m\n")
    msg = EnvManager._pip_summary(raw)
    assert "\x1b" not in msg and "yanked" not in msg
    assert "latest available: 1.52, 1.53" in msg and "1.3," not in msg
    assert msg.endswith("No matching distribution found for nx==99")


def test_logistic_model_learns_a_separable_signal():
    from specdrift.ranking.learned import FEATURES, LogisticModel

    d = len(FEATURES)
    X = [[float(i % 2)] + [0.0] * (d - 2) + [1.0] for i in range(200)]
    y = [i % 2 for i in range(200)]
    m = LogisticModel.fit(X, y)
    assert m.predict(X[1]) > 0.9 and m.predict(X[0]) < 0.1
    assert LogisticModel.from_dict(m.to_dict()).predict(X[1]) == m.predict(X[1])


def test_learned_features_rank_direct_use_of_removed_api_first():
    from specdrift.ranking.learned import FEATURES, extract_features
    from specdrift.symbols import ApiIndex, SymbolGraph, SymbolResolver

    old = {"package": "p", "symbols": [sym("p.old_fn"), sym("p.keep")]}
    new = {"package": "p", "symbols": [sym("p.keep")]}
    changes = diff_surfaces(old, new)
    index = ApiIndex.from_surfaces(old, new)
    exs = [Example("a.md#L1", "a.md", 1, "import p\np.old_fn()\n"), Example("b.md#L1", "b.md", 1, "import p\np.keep()\n")]
    graph = SymbolGraph()
    for e in exs:
        graph.add(SymbolResolver(index).resolve(e))
    from specdrift.ranking.rankers import RankingInput
    f = extract_features(RankingInput(exs, changes, graph))
    i = FEATURES.index("direct_removed")
    assert f["a.md#L1"][i] > 0 and f["b.md#L1"][i] == 0
    assert f["a.md#L1"][FEATURES.index("graph_distance")] == 0.0


def test_average_precision_and_needed_share():
    from specdrift.ltr_eval import _needed, average_precision

    assert average_precision(["a", "b", "c"], {"a", "c"}) == (1 + 2 / 3) / 2
    assert _needed(["a", "b", "c", "d"], {k: 1.0 for k in "abcd"}, {"a", "c"}, 1.0) == (0.75, 0.75)


def test_corpus_fence_keeps_doctest_structure():
    from specdrift.corpus import _fence_lines

    lines = _fence_lines(["import p"], [
        {"source": "for i in range(2):\n    print(i)\n", "want": "0\n1\n", "skip": False},
        {"source": "slow()\n", "want": "", "skip": True},
        {"source": "x\n", "want": "<BLANKLINE>\n>>> odd\n", "skip": False}])
    assert lines == [">>> import p", ">>> for i in range(2):", "...     print(i)", "0", "1", ">>> x", "", " >>> odd"]
    code, expected = doctest_to_code(lines)
    assert "slow" not in code and code.startswith("import p\nfor i in range(2):\n    print(i)")


def test_cosmetic_changes_are_separated_from_real_output_changes():
    from specdrift.verdict import cosmetic_difference

    def run(*vals, stdout=""):
        return ExecResult("ok", 0.1, stdout, observations=[[i + 1, v] for i, v in enumerate(vals)])

    assert cosmetic_difference(run("12", "True"), run("np.int64(12)", "np.True_")) == "scalar repr"
    assert cosmetic_difference(run("numpy.datetime64('2011-10-03')"), run("np.datetime64('2011-10-03')")) == "scalar repr"
    assert cosmetic_difference(run("array([-1.0e+00,  7.04e-17])"), run("array([-1.0e+00,  7.62e-17])")) == "float rounding"
    assert cosmetic_difference(run("array([2.+0.j, 0.+0.j])"),
                               run("array([2.00000000e+00-3.82e-32j, 1.50e-48+1.27e-33j])")) == "float rounding"
    assert cosmetic_difference(run("(1-2j)"), run("np.complex128(1-2j)")) == "scalar repr"
    assert cosmetic_difference(run("array([[ 0.89442719+0.j, -0.        +0.4472136j]])"),
                               run("array([[ 8.94427191e-01+0.j,  2.42715623e-17+0.4472136j]])")) == "float rounding"
    # Real changes stay real.
    assert cosmetic_difference(run("84.33"), run("84.33333333333333")) is None
    assert cosmetic_difference(run("[array([1])]"), run("(array([1]),)")) is None
    assert cosmetic_difference(run("matrix([[1.]])"), run("array([[1.]])")) is None


def test_parameterless_classes_with_unrelated_names_are_not_renames():
    old = {"package": "p", "symbols": [sym("p.RankWarning", kind="class", doc="Issued by polyfit."), sym("p.keep")]}
    new = {"package": "p", "symbols": [sym("p.clongdouble", kind="class", doc="Complex number type."), sym("p.keep")]}
    removed = next(c for c in diff_surfaces(old, new) if c.kind == "REMOVED")
    assert "renamed_to" not in removed.hints


def test_name_moved_to_another_module_is_detected():
    old = {"package": "p", "symbols": [sym("p.RankWarning", kind="class")]}
    new = {"package": "p", "symbols": [sym("p.exceptions.RankWarning", kind="class"),
                                       sym("p.tests.test_x.RankWarning", kind="class")]}
    removed = next(c for c in diff_surfaces(old, new) if c.kind == "REMOVED")
    assert removed.hints["renamed_to"] == "p.exceptions.RankWarning" and removed.hints["moved"]


def test_treesitter_fallback_keeps_aliases_in_broken_snippet():
    import pytest
    pytest.importorskip("tree_sitter_python")
    from specdrift.models import Example
    from specdrift.symbols import ApiIndex, SymbolResolver
    idx = ApiIndex(["pkg"], classes=["pkg.Graph"])
    code = "import pkg as p\nG = p.Graph()\nG.add_edge(1, 2)\nG.nodes(data=\n"
    res = SymbolResolver(idx).resolve(Example("x#L1", "x.md", 1, code))
    assert not res.parse_ok
    assert {"pkg.Graph", "pkg.Graph.add_edge"} <= res.symbols
