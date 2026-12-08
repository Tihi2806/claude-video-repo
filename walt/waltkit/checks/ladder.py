"""The proof ladder of Phase 1 (claude/waltkit-plan-2026-12-08.md), rungs 0-3. A rung says "isto" or "nije isto"; "almost" does not exist.
  0 text    every moved function has the same syntax tree (AST) as the original; a difference must be on the list (MOVED / REASONS) with a reason
  1 timing  every module-level value of the part (T... moments, cuts, subtitles, chips, zoom, Tracks and Actors inside) equals the old one
  2 sound   voice.wav, cues.json, events.json, out/mix.wav: same MD5
  3 drawing the hash of every 10th raw frame is the same
usage: python3 -m waltkit.checks.ladder ast <old.py> <new.py> [--part]      rung 0 for one file pair
       python3 -m waltkit.checks.ladder data <target>                      (internal) the part's values as JSON
       python3 -m waltkit.checks.ladder part <old film.py> <new target> [--raw]   rungs 0-3 for one part (old target = old-style file in its build folder)"""
import ast, difflib, hashlib, json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.realpath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))

# ------------------------------------------------------------------ rung 0
class _Self(ast.NodeTransformer):
    """a Film method as the old global function: drop `self`, self.X -> X, renamed methods back to the old names"""
    REN = {"chip_layer": "chips", "chips_short": "chips", "subtitle_short": "subtitle", "render_short": "render", "frame_short": "frame", "_chunks_words": "_chunks"}
    def visit_Attribute(self, n):
        self.generic_visit(n)
        if isinstance(n.value, ast.Name) and n.value.id == "self": return ast.copy_location(ast.Name(id=self.REN.get(n.attr, n.attr), ctx=n.ctx), n)
        return n
def norm_method(fn):
    fn = ast.parse(ast.unparse(fn)).body[0]; fn.decorator_list = []
    if fn.args.args and fn.args.args[0].arg == "self": fn.args.args = fn.args.args[1:]
    fn.name = _Self.REN.get(fn.name, fn.name); return _Self().visit(fn)
def dump(n): return ast.dump(n, include_attributes=False)
def _nodoc(fn):
    fn = ast.parse(ast.unparse(fn)).body[0]
    if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(fn.body[0].value, ast.Constant) and isinstance(fn.body[0].value.value, str): fn.body = fn.body[1:]
    return fn
def defs(tree, prefix=""):
    out = {}
    for n in tree.body if hasattr(tree, "body") else []:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out[prefix + n.name] = n
            if isinstance(n, ast.ClassDef): out.update(defs(n, prefix + n.name + "."))
    return out
def stmts(tree, main=False):
    """module-level statements; main=True: a def main() and the `if __name__` line count as the statements they run (a script made into main())"""
    out = []
    for n in tree.body:
        if main and isinstance(n, ast.FunctionDef) and n.name == "main": out += [x for x in n.body if not isinstance(x, ast.FunctionDef)]
        elif main and isinstance(n, ast.If) and "__main__" in ast.unparse(n.test): continue
        elif not isinstance(n, (ast.FunctionDef, ast.ClassDef)): out.append(n)
    return out
def short(n, w=110): s = ast.unparse(n).replace("\n", " ⏎ "); return s if len(s) <= w else s[:w - 1] + "…"

def film_defs():
    t = ast.parse(open(os.path.join(ROOT, "waltkit", "film.py")).read()); fd = defs(t); out = {}
    for name in ("Film.chip_layer", "Film._chunks", "Film._chunks_words", "Film.subtitle", "Film.render", "Film.frame",
                 "Film.wrap", "Film.chips_short", "Film.subtitle_short", "Film.render_short", "Film.frame_short"):
        out[name] = norm_method(fd[name])
    out["_norm"] = fd["_norm"]; return out
TAIL = {"long": {"chips": ["Film.chip_layer"], "_chunks": ["Film._chunks", "Film._chunks_words"], "subtitle": ["Film.subtitle"], "render": ["Film.render"],
                 "frame": ["Film.frame"], "_norm": ["_norm"], "WT": [], "CS": [], "CE": []},
        "short": {"chips": ["Film.chips_short"], "subtitle": ["Film.subtitle_short"], "render": ["Film.render_short"], "frame": ["Film.frame_short"],
                  "wrap": ["Film.wrap"], "WT": [], "CS": [], "CE": []}}
REASONS = {   # a function that left a part and is not the same tree in film.py: why
    "chips": "film.py has chapter 8's chips (it reads *side: a chip on the left); with no side the arithmetic is the same",
    "_chunks": "film.py has the _chunks of chapters 3-8 (a \"|\" in `show` forces a break); chapters 1 and 2 have no \"|\" in their scripts, so it gives the same subtitles (rung 1)",
    "render": "film.py has the render with ZOOM (chapter 3 on); the older render is ZOOM = (1.0, W / 2, 560): z0 * x = x exactly; the cold open's scenes get t0, t1 from Film(span=True)",
    "WT": "Film.timing(): the same body, with `lead` and `strip` as the part's parameters (cold open: 0.08 and no \":\")",
    "CS": "Film.timing()", "CE": "Film.timing()"}

def rung0(old_path, new_path, part=False, layout="long", main=False):
    """returns (verdict, lines)"""
    a, b = ast.parse(open(old_path).read()), ast.parse(open(new_path).read()); da, db = defs(a), defs(b); lines = []; bad = 0
    if main and "main" in db: db.update({x.name: x for x in db["main"].body if isinstance(x, ast.FunctionDef)})   # functions the script defined, now inside main()
    fdefs = film_defs() if part else {}
    for name, n in da.items():
        if name in db:
            if dump(n) == dump(db[name]): continue
            bad += 1; lines.append(f"  RAZLIČITO  {name}")
            for l in list(difflib.unified_diff(ast.unparse(n).splitlines(), ast.unparse(db[name]).splitlines(), lineterm="", n=0))[2:12]: lines.append("     " + l)
        elif part and name in TAIL[layout]:
            cands = TAIL[layout][name]; same = [c for c in cands if dump(fdefs[c]) == dump(ast.parse(ast.unparse(n)).body[0])]
            nodoc = [c for c in cands if dump(_nodoc(fdefs[c])) == dump(_nodoc(ast.parse(ast.unparse(n)).body[0]))]
            if same: lines.append(f"  u film.py  {name} = {same[0]} (isto stablo)")
            elif nodoc: lines.append(f"  u film.py  {name} = {nodoc[0]} (isto stablo; drugi samo docstring)")
            elif name in REASONS: lines.append(f"  u film.py  {name}: {REASONS[name]}")
            else: bad += 1; lines.append(f"  RAZLIČITO  {name} -> {cands} (nema razloga na spisku)")
        else: bad += 1; lines.append(f"  NESTALO    {name}")
    for name in db:
        if main and name == "main": continue
        if name not in da: lines.append(f"  novo       {name}" + ("  (telo = stari blok `events` iz __main__)" if name == "events" else ""))
    # module-level statements outside functions: what was removed and what was added
    la, lb = stmts(a, main), stmts(b, main); sa, sb = [dump(x) for x in la], [dump(x) for x in lb]
    rem, add = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
        if op in ("replace", "delete"): rem += la[i1:i2]
        if op in ("replace", "insert"): add += lb[j1:j2]
    lines.append(f"  naredbe van funkcija: {len(sa)} stare, {len(sb)} nove; {len(sa) - len(rem)} iste, istim redom; uklonjeno {len(rem)}, dodato {len(add)}")
    for x in rem: lines.append("    - " + short(x))
    for x in add: lines.append("    + " + short(x))
    return ("isto" if bad == 0 else "nije isto"), lines

def events_block(path):
    """the old `elif mode == "events":` statements (without the json.dump / print) vs the new events() body (without `return E_`)"""
    t = ast.parse(open(path).read())
    for n in t.body:
        if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test):
            x = n.body[-1]
            while isinstance(x, ast.If):
                if "'events'" in ast.unparse(x.test): return x.body
                x = x.orelse[0] if x.orelse else None
    return None

def rung0_events(old_path, new_path):
    old = events_block(old_path); new = defs(ast.parse(open(new_path).read())).get("events")
    if "events" in defs(ast.parse(open(old_path).read())):
        od = defs(ast.parse(open(old_path).read())).get("events"); return ("isto" if od is not None and dump(od) == dump(new) else "nije isto"), "events() je već bio funkcija"
    ob = [dump(x) for x in old if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and ast.unparse(x.value.func) in ("json.dump", "print"))]
    nb = [dump(x) for x in new.body[:-1]]; ret = ast.unparse(new.body[-1])
    return ("isto" if ob == nb and ret == "return E_" else "nije isto"), f"{len(ob)} naredbi iz `elif mode == 'events'` = telo events() ({len(nb)}), plus `{ret}`"

# ------------------------------------------------------------------ rung 1
def _val(v, depth=0, seen=None):
    import numpy as np
    seen = seen if seen is not None else set()
    if isinstance(v, bool) or v is None or isinstance(v, (int, str)): return v
    if isinstance(v, float): return ["f", v.hex()] if math.isfinite(v) else ["f", repr(v)]
    if isinstance(v, (np.floating, np.integer)): return ["np", float(v).hex()]
    if isinstance(v, np.ndarray): return ["nd", list(v.shape), str(v.dtype), hashlib.md5(np.ascontiguousarray(v).tobytes()).hexdigest()]
    if isinstance(v, (list, tuple)): return [_val(x, depth + 1, seen) for x in v]
    if isinstance(v, (set, frozenset)): return ["set"] + sorted(json.dumps(_val(x, depth + 1, seen)) for x in v)
    if isinstance(v, dict): return {str(k): _val(x, depth + 1, seen) for k, x in v.items()}
    if callable(v) or type(v).__name__ == "module": return ["fn", getattr(v, "__qualname__", getattr(v, "__name__", "?"))]
    if hasattr(v, "__dict__") and depth < 6 and id(v) not in seen:
        seen.add(id(v)); return ["obj", type(v).__name__, {k: _val(x, depth + 1, seen) for k, x in vars(v).items()}]
    return ["?", type(v).__name__]

def data(target):
    sys.path.insert(0, ROOT); from waltkit.checks.rawhash import load
    m = load(target); g = {k: v for k, v in vars(m).items() if not k.startswith("__") and type(v).__name__ != "module"}
    f = g.pop("film", None)
    if f is not None:
        for k in ("D", "CUES", "SCRIPT", "SHOW", "CHUNKS", "CHIPS", "CUT", "ZOOM", "SUB", "DUR", "FPS"):
            if k not in g and getattr(f, k, None) is not None: g[k] = getattr(f, k)
        if "SCENES" not in g: g["SCENES"] = f.SCENES
    g.pop("Film", None)
    out = {}
    for k, v in g.items():
        if k in ("HERE", "CH1", "K", "CAVEAT", "ELITE", "LORA", "LORA_I", "MONT", "FONTS", "KIT", "OUT"): continue   # paths (fonts: same files, MD5; rung 3) and chapter 1 itself (checked as chapter 1)
        if callable(v) and not isinstance(v, type): continue                     # functions: rung 0
        if isinstance(v, type): continue
        out[k] = _val(v)
    return out

def rung1(old_target, new_target, old_layout="long", old_py=None):
    env = dict(os.environ, PYTHONPATH=ROOT)
    def get(t):
        py = (old_py or sys.executable) if t == old_target else sys.executable
        r = subprocess.run([py, "-m", "waltkit.checks.ladder", "data", t], capture_output=True, text=True, env=env)
        if r.returncode: raise SystemExit(r.stderr[-3000:])
        return json.loads(r.stdout)
    a, b = get(old_target), get(new_target); lines = []; bad = 0
    if old_target.endswith(".py") and b.get("SHOW") and "SHOW" not in a: b.pop("SHOW")
    if "SCRIPT" in b and "SCRIPT" not in a: b.pop("SCRIPT")          # the cold open and the Short did not load the script as SCRIPT
    if "SHOW" in b and "SHOW" not in a: b.pop("SHOW")
    if "SCENES" in a and "SCENES" in b and a["SCENES"] != b["SCENES"] and all(isinstance(x, list) and x[0] == "fn" for x in b["SCENES"]):
        if all("<lambda>" in x[1] for x in b["SCENES"]): b["SCENES"] = a["SCENES"]   # Film(span=True) wraps each scene to pass t0, t1
    for k in sorted(set(a) | set(b)):
        if k not in b: bad += 1; lines.append(f"  samo staro: {k}")
        elif k not in a: lines.append(f"  samo novo: {k}")
        elif a[k] != b[k]: bad += 1; lines.append(f"  RAZLIČITO: {k}")
    n_t = sum(1 for k in a if k[:1] == "T" and k in b and a[k] == b[k])
    lines.insert(0, f"  {len(a)} vrednosti; iste {sum(1 for k in a if k in b and a[k] == b[k])} (od toga trenutaka T...: {n_t}); CUT {len(a.get('CUT', []))} rezova, "
                    f"{len(a.get('CHUNKS') or [])} titlova, {len(a.get('CHIPS', []))} čipova")
    return ("isto" if bad == 0 else "nije isto"), lines

# ------------------------------------------------------------------ rungs 2 and 3
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
def rung2(old_dir, new_dir):
    lines = []; bad = 0
    for f in ("voice.wav", "cues.json", "events.json", "out/mix.wav"):
        a, b = md5(os.path.join(old_dir, f)), md5(os.path.join(new_dir, f)); ok = a is not None and a == b; bad += not ok
        lines.append(f"  {f:<12} {a} {'=' if ok else '≠'} {b}")
    return ("isto" if bad == 0 else "nije isto"), lines
def rung3(old_txt, new_txt):
    a = dict(l.split() for l in open(old_txt)); b = dict(l.split() for l in open(new_txt)); same = sum(1 for k in a if b.get(k) == a[k])
    ok = same == len(a) == len(b)
    return ("isto" if ok else "nije isto"), [f"  {same} od {len(a)} kadrova isti (novo: {len(b)}); heš liste {md5(old_txt)} {'=' if ok else '≠'} {md5(new_txt)}"]

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "data": print(json.dumps(data(sys.argv[2])))
    elif cmd == "ast":
        v, ls = rung0(sys.argv[2], sys.argv[3], part="--part" in sys.argv, main="--main" in sys.argv); print(v); print("\n".join(ls))
