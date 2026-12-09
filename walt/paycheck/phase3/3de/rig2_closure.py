"""Phase 3e: what waltkit/rig2.py needs for the names other kit files import from it (rig.py: FACES, eye(), toon() ...). rig2 is never
star-imported, so nothing else can reach its globals. Exact: closure over Name references from those exports, inside rig2.
usage: python3 rig2_closure.py <rig2.py> -> the top-level names to keep and the ones no film reaches (with lines)"""
import ast, sys
src = open(sys.argv[1]).read(); t = ast.parse(src)
EXPORTS = {"FACES", "FACE_KEYS", "face_side", "eye", "mixc", "toon", "_union", "_stroked", "_poly", "_circ", "_oval"}
defs = {}                                       # name -> node (an element of a tuple assignment maps to its value)
for n in t.body:
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): defs[n.name] = n
    elif isinstance(n, ast.Assign):
        tg = n.targets[0]
        if isinstance(tg, ast.Name): defs[tg.id] = n.value
        elif isinstance(tg, ast.Tuple): defs.update({x.id: v for x, v in zip(tg.elts, n.value.elts)})
names = lambda node: {x.id for x in ast.walk(node) if isinstance(x, ast.Name)}
keep, todo = set(), list(EXPORTS)
while todo:
    k = todo.pop()
    if k in keep or k not in defs: continue
    keep.add(k); todo += list(names(defs[k]))
print("keep:", sorted(keep, key=lambda k: defs[k].lineno))
print("out:", [(k, defs[k].lineno) for k in sorted(set(defs) - keep, key=lambda k: defs[k].lineno)])
