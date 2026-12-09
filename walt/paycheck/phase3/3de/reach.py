"""Phase 3e: which kit definitions no film, test, template or walt command reaches. Conservative: a definition is reached when its name
appears in reached code as a name, an attribute, an import or any identifier inside a string (templates, getattr, __all__).
Roots: every file under episodes/ and tests/, the walt script and setup.sh, module-level statements of every kit module
(they run on import; includes the CLI under `if __name__`). Nodes: top-level defs, classes, methods, and top-level assignments of kit modules.
usage: python3 reach.py [ROOT]   -> unreachable nodes with file, line span and bytes"""
import ast, os, re, sys, json
R = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("WALT_ROOT", ".")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
def pyfiles(d, skip=()):
    for a, ds, fs in os.walk(os.path.join(R, d)):
        ds[:] = [x for x in ds if x != "__pycache__" and os.path.join(a, x) not in skip]
        for f in fs:
            if f.endswith(".py"): yield os.path.join(a, f)
TEXT_ONLY = set(filter(None, os.environ.get("NOT_A_ROOT", "").split(",")))   # names that appear in strings only as text (the walt command)
STRICT = os.environ.get("STRICT") == "1"           # 1: docstrings never count; other strings count only in waltkit/tools (the templates of walt new)
def _docs(node):
    ids = set()
    for n in ast.walk(node):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
           and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str): ids.add(id(n.body[0].value))
    return ids
CUR = [""]
def refs(node):
    out = set(); docs = _docs(node)
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and (id(n) in docs or (STRICT and "/waltkit/tools/" not in CUR[0])): continue
        if isinstance(n, ast.Name): out.add(n.id)
        elif isinstance(n, ast.Attribute): out.add(n.attr)
        elif isinstance(n, ast.alias): out.update(n.name.split(".")); out.add(n.asname or "")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str): out.update(set(IDENT.findall(n.value)) - TEXT_ONLY)
    return out
KIT = [f for f in pyfiles("waltkit", skip=(os.path.join(R, "waltkit", "compat"),))]
nodes = []                                    # (file, name, kind, node)
roots = set()
for f in KIT:
    CUR[0] = f; t = ast.parse(open(f).read())
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): nodes.append((f, n.name, "def", n))
        elif isinstance(n, ast.ClassDef):
            nodes.append((f, n.name, "class", ast.Module(body=[x for x in n.body if not isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))] + n.decorator_list + n.bases, type_ignores=[])))
            for m in n.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if m.name.startswith("__") and m.name.endswith("__"): roots |= refs(m)
                    else: nodes.append((f, f"{n.name}.{m.name}", "method", m))
        elif isinstance(n, ast.Assign) and all(isinstance(x, ast.Name) for x in n.targets) and len(n.targets) == 1 and n.targets[0].id != "__all__":
            nodes.append((f, n.targets[0].id, "assign", n))
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Tuple) and isinstance(n.value, ast.Tuple) \
             and len(n.targets[0].elts) == len(n.value.elts) and all(isinstance(x, ast.Name) for x in n.targets[0].elts):
            for x, v in zip(n.targets[0].elts, n.value.elts):          # a, b = 1, 2: each name is its own node (its value is the matching element)
                v.lineno, v.end_lineno = n.lineno, n.end_lineno; nodes.append((f, x.id, "assign-in-tuple", v))
        else: roots |= refs(n)
for f in list(pyfiles("episodes")) + list(pyfiles("tests")): CUR[0] = f; roots |= refs(ast.parse(open(f).read()))
FILE_OF = {i: x[0] for i, x in enumerate(nodes)}
for f in ("walt", "waltkit/setup.sh"): roots |= set(IDENT.findall(open(os.path.join(R, f)).read()))
for w in filter(None, os.environ.get("NOT_A_ROOT", "").split(",")): roots.discard(w)   # names that are roots only as text (the walt command)
reached = set(roots); done = set(); changed = True
while changed:
    changed = False
    for i, (f, name, kind, n) in enumerate(nodes):
        if i in done: continue
        key = name.split(".")[-1]
        if key in reached:
            CUR[0] = f; done.add(i); reached |= refs(n); changed = True
out = []
if os.environ.get("WHY"):                       # WHY=name: which reached nodes / roots mention it
    w = os.environ["WHY"]; print("root" if w in roots else "not a root", file=sys.stderr)
    for i in sorted(done):
        f, name, kind, n = nodes[i]; CUR[0] = f
        if w in refs(n): print("  reached by", os.path.relpath(f, R), name, file=sys.stderr)
for i, (f, name, kind, n) in enumerate(nodes):
    if i in done: continue
    src = open(f).read().splitlines(keepends=True); a = (n.decorator_list[0].lineno if getattr(n, "decorator_list", None) else n.lineno) if hasattr(n, "lineno") else 0
    b = getattr(n, "end_lineno", a); out.append({"file": os.path.relpath(f, R), "name": name, "kind": kind, "lines": [a, b], "bytes": sum(len(x) for x in src[a - 1:b]) if a else 0})
json.dump(out, sys.stdout, indent=0); print()
print(f"# {len(out)} unreachable of {len(nodes)} nodes, {sum(o['bytes'] for o in out)} bytes", file=sys.stderr)
