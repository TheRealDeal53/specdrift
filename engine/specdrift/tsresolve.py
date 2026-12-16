"""Error-tolerant symbol resolution with Tree-sitter.

Python's `ast` rejects a snippet with any syntax error (documentation often cuts examples short
or elides them with `...`), and the AST resolver then falls back to matching dotted names in
the text, which loses import aliases and variable types. Tree-sitter still builds a tree around
the broken part, so this resolver runs the same import-alias and assignment-type propagation as
the AST resolver over every intact statement.
"""
from __future__ import annotations

from .symbols import ApiIndex, ResolvedExample, SymbolUse, _Instance

_PARSER = None


def _parser():
    global _PARSER
    if _PARSER is None:
        import tree_sitter_python
        from tree_sitter import Language, Parser
        _PARSER = Parser(Language(tree_sitter_python.language()))
    return _PARSER


class TreeSitterResolver:
    def __init__(self, index: ApiIndex):
        self.index = index

    def resolve_code(self, example_id: str, code: str) -> ResolvedExample:
        src = code.encode()
        tree = _parser().parse(src)
        res = ResolvedExample(example_id)
        res.parse_ok = not tree.root_node.has_error
        _Walker(self.index, res, src).stmt(tree.root_node)
        return res


class _Walker:
    def __init__(self, index: ApiIndex, res: ResolvedExample, src: bytes):
        self.index, self.res, self.src = index, res, src
        self.names: dict[str, object] = {}

    def text(self, n) -> str:
        return self.src[n.start_byte:n.end_byte].decode("utf-8", "replace")

    def use(self, q: str, n, kind: str, keywords: tuple[str, ...] = ()) -> None:
        self.res.uses.append(SymbolUse(q, n.start_point[0] + 1, n.start_point[1], n.end_point[1], kind, keywords))

    # -- statements -----------------------------------------------------------------
    def stmt(self, n) -> None:
        t = n.type
        if t == "import_statement":
            for ch in n.named_children:
                if ch.type == "aliased_import":
                    name, alias = self.text(ch.child_by_field_name("name")), self.text(ch.child_by_field_name("alias"))
                    self.names[alias] = name
                elif ch.type == "dotted_name":
                    name = self.text(ch)
                    alias = None
                    self.names[name.split(".")[0]] = name.split(".")[0]
                else:
                    continue
                self.res.imports.add(name.split(".")[0])
                if self.index.in_scope(name):
                    self.use(self.index.canonical(name), ch, "import")
        elif t == "import_from_statement":
            mod = n.child_by_field_name("module_name")
            if mod is None or mod.type == "relative_import":
                return
            m = self.text(mod)
            self.res.imports.add(m.split(".")[0])
            for ch in n.children_by_field_name("name"):
                if ch.type == "aliased_import":
                    name, local = self.text(ch.child_by_field_name("name")), self.text(ch.child_by_field_name("alias"))
                else:
                    name = local = self.text(ch)
                q = self.index.canonical(f"{m}.{name}")
                self.names[local.split(".")[-1]] = q
                if self.index.in_scope(q):
                    self.use(q, ch, "import")
        elif t == "assignment":
            right = n.child_by_field_name("right")
            left = n.child_by_field_name("left")
            value = self.eval(right) if right is not None else None
            if left is not None and left.type == "identifier":
                if value is None:
                    self.names.pop(self.text(left), None)
                else:
                    self.names[self.text(left)] = value
            elif left is not None:
                self.eval(left)
        elif t in ("expression_statement",):
            for ch in n.named_children:
                self.stmt(ch) if ch.type == "assignment" else self.eval(ch)
        elif t in ("module", "block", "ERROR", "if_statement", "for_statement", "while_statement", "with_statement",
                   "try_statement", "function_definition", "class_definition", "else_clause", "elif_clause",
                   "except_clause", "finally_clause", "with_clause", "decorated_definition"):
            for ch in n.named_children:
                self.stmt(ch)
        elif n.is_named:
            self.eval(n)

    # -- expressions -------------------------------------------------------------------
    def eval(self, n) -> object:
        t = n.type
        if t == "identifier":
            value = self.names.get(self.text(n))
            if isinstance(value, str) and self.index.in_scope(value) and "." in value:
                self.use(value, n, "name")
            return value
        if t == "attribute":
            base = self.eval(n.child_by_field_name("object"))
            attr = n.child_by_field_name("attribute")
            if attr is None:
                return None
            a = self.text(attr)
            if isinstance(base, str):
                q = self.index.canonical(f"{base}.{a}")
            elif isinstance(base, _Instance):
                q = f"{base.cls}.{a}"
            else:
                return None
            if self.index.in_scope(q):
                self.use(q, attr, "attr")
            return q
        if t == "call":
            target = self.eval(n.child_by_field_name("function"))
            kws = []
            args = n.child_by_field_name("arguments")
            if args is not None:
                for a in args.named_children:
                    if a.type == "keyword_argument":
                        k, v = a.child_by_field_name("name"), a.child_by_field_name("value")
                        if k is not None:
                            kws.append(self.text(k))
                        if v is not None:
                            self.eval(v)
                    else:
                        self.eval(a)
            if not isinstance(target, str) or not self.index.in_scope(target):
                return None
            self.use(target, n, "call", tuple(kws))
            if target in self.index.classes or (target.rsplit(".", 1)[-1][:1].isupper() and target not in self.index.returns):
                return _Instance(target)
            ret = self.index.returns.get(target)
            return _Instance(ret) if ret and ret in self.index.classes else None
        if t == "assignment":
            self.stmt(n)
            return None
        for ch in n.named_children:
            self.eval(ch)
        return None
