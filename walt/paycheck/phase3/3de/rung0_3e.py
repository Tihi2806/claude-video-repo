"""Phase 3e, rung 0: every top-level statement that stays in a kit file has the same syntax tree (AST) as before; the differences are exactly
the list below, each with its reason. usage: python3 rung0_3e.py <before dir> <after dir>   (dirs that hold waltkit/)"""
import ast, sys, os
OUT = {"waltkit/draw.py": {"walt"},
       "waltkit/rig2.py": {"TAN_L,TAN,BAND,BACK,INSIDE,TAB,STI", "SHOE_HI", "_rr", "_pol", "_finger", "HANDS", "_finger_path", "hand", "hose_c", "shoe",
                           "brow", "mouth", "bill2", "DEFAULT", "BW,BH,LEG,ARM_L,LEG_L", "walt2"},
       "waltkit/__init__.py": set()}
CHANGED = {("waltkit/draw.py", "<doc>"): "the docstring says the pilot's walt() is out",
           ("waltkit/rig2.py", "<doc>"): "the docstring describes what is left (eyes and faces) and where the rest is",
           ("waltkit/__init__.py", "<doc>"): "the docstring: rig2 and compat/ as they now are",
           ("waltkit/rig2.py", "GLOVE,GLOVE_SH,MOUTH,TONGUE,EYEW"): "only EYEW is read by what is left (eye()); the four glove and mouth colours were read by hand() and mouth()"}
def name(n):
    if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str): return "<doc>"
    if hasattr(n, "name"): return n.name
    if isinstance(n, ast.Assign):
        t = n.targets[0]; return t.id if isinstance(t, ast.Name) else ",".join(x.id for x in t.elts) if isinstance(t, ast.Tuple) else None
    return None
dump = lambda n: ast.dump(n, include_attributes=False)
a_dir, b_dir = sys.argv[1], sys.argv[2]; bad = 0
for f, out in OUT.items():
    A = ast.parse(open(os.path.join(a_dir, f)).read()).body; B = ast.parse(open(os.path.join(b_dir, f)).read()).body
    gone = [n for n in A if name(n) in out]; keepA = [n for n in A if name(n) not in out]
    rows = []
    if len(keepA) != len(B): rows.append(f"  NOT THE SAME: {len(keepA)} statements expected, {len(B)} found"); bad += 1
    for x, y in zip(keepA, B):
        nx, ny = name(x), name(y)
        if dump(x) == dump(y): continue
        why = CHANGED.get((f, nx))
        if why and nx in (ny, "GLOVE,GLOVE_SH,MOUTH,TONGUE,EYEW"): rows.append(f"  listed  {nx} -> {ny}: {why}")
        else: rows.append(f"  NOT THE SAME: {nx} / {ny} (line {x.lineno} / {y.lineno})"); bad += 1
    missing = out - {name(n) for n in gone}
    if missing: rows.append(f"  NOT THE SAME: not found before: {missing}"); bad += 1
    print(f"{f}: {len(B)} statements, {len(keepA) - len(rows)} isto ... out: {', '.join(name(n) for n in gone) or '-'}")
    print("\n".join(rows)) if rows else None
print("rung 0:", "isto (all other statements have the same AST)" if not bad else f"nije isto ({bad})")
sys.exit(1 if bad else 0)
