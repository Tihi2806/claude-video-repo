"""Phase 1e: one part of the old paycheck code -> episodes/paycheck/<part>/ (scenes.py + script.json + part.json [+ calc8.py]).
Only the head (loading, WT / CS / CE) and the tail (chips, subtitles, render, frame, command line) change; the scenes are not touched.
Every replacement is asserted: the old head must be exactly the expected text; the tail may hold only the known statements.
The source is the approved code with its patch applied once (paycheck/b/<part>/, made like paycheck-join/build-all.sh); that text becomes the source.
usage: python3 phase1_parts.py <part> [<part> ...]      (parts: co ch1 ... ch8 short1)"""
import ast, json, os, shutil, sys, textwrap
R = os.environ.get("WALT_ROOT", "/home/claude/walt"); B = os.path.join(R, "paycheck", "b"); EP = os.path.join(R, "episodes", "paycheck")
FILM = {"co": "coldopen15.py", "ch5": "ch5r.py", "short1": "short1.py"}
SCRIPT = {"co": "script-long.json", "ch5": "script-ch5r.json", "short1": "script-short.json"}
OUTN = {"co": "walt-paycheck-coldopen", "ch5": "walt-paycheck-ch5-v2", "short1": "walt-short-01-payday-weigh-in-v5"}
A1 = [["walt's", "waltz"]]; A5 = [["walt's", "waltz"], ["wallet's", "wallets"]]
ALIGN = {"co": A1, "ch1": A1, "ch2": A1, "ch3": A1, "ch4": [["walt's", "waltz"], ["fyka", "mica"]], "ch5": A5, "ch6": A5, "ch7": A5,
         "ch8": [["walt's", "waltz"], ["wallet's", "wallets"], ["reefund", "refund"]], "short1": None}
MARKS = {"ch1": "T, L, wob, path_of, pin, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I", "ch5": "T, L, wob, path_of, pin, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I",
         "ch8": "T, L, wob, path_of, pin, the_pencil, zig, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I"}
MARKS0 = "T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I"
WT_LONG = 'def WT(cue, word, n=0, lead=0.0):\n    ws = [w for w in CUES[cue]["words"] if w["text"].lower().strip(".,?!:").replace("\'s", "") == word]; return ws[n]["start"] - lead\ndef CS(cue): return CUES[cue]["start"]\ndef CE(cue): return CUES[cue]["end"]\n'

def old_head(p):
    """the exact old head of each part (from `import json` to `def CE`)"""
    sc = SCRIPT.get(p, f"script-{p}.json"); m = MARKS.get(p, MARKS0)
    load = 'D = json.load(open(os.path.join(HERE, "cues.json"))); CUES = {c["id"]: c for c in D["cues"]}; DUR = D["duration"] - 1.2'
    scr = f'SCRIPT = {{c["id"]: c for c in json.load(open(os.path.join(HERE, "{sc}")))["cues"]}}\n'
    if p == "co":
        return ('import json, math, os, subprocess, sys\nimport numpy as np\nfrom walt15 import *\nHERE = os.path.dirname(os.path.abspath(__file__)); FPS = int(os.environ.get("FPS", "60"))\n'
                'D = json.load(open(os.path.join(HERE, "cues.json"))); CUES = {c["id"]: c for c in D["cues"]}; DUR = D["duration"]\n'
                + WT_LONG.replace("lead=0.0", "lead=0.08").replace('strip(".,?!:")', 'strip(".,?!")'))
    if p == "short1":
        return ('import json, math, os, subprocess, sys\nimport numpy as np\nfrom anim15 import *\nHERE = os.path.dirname(os.path.abspath(__file__)); FPS = int(os.environ.get("FPS", "60")); VW, VH = 1080, 1920\n'
                'D = json.load(open(os.path.join(HERE, os.environ.get("CUES", "cues.json")))); CUES = {c["id"]: c for c in D["cues"]}; DUR = D["duration"]\n'
                'SHOW = {c["id"]: c.get("show", c["text"]) for c in json.load(open(os.path.join(HERE, os.environ.get("SCRIPT", "script-short.json"))))["cues"]}   # subtitles show figures as digits ($200, 6.2%), the voice script spells them (CEO 3.12. 08:59)\n'
                + WT_LONG)
    if p == "ch1":
        return ('import json, math, os, random, subprocess, sys\nimport numpy as np\nHERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("KIT", HERE)\n'
                'os.environ.setdefault("FONTS", os.path.join(HERE, "fonts") if os.path.isdir(os.path.join(HERE, "fonts")) else "/home/claude/fonts")\n'
                f'from anim15 import *\nfrom identity import {m}\nFPS = int(os.environ.get("FPS", "60"))\n'
                + load + '                                                # the voice file keeps a longer tail; the chapter ends 1.6 s after the last word\n' + scr + WT_LONG)
    if p in ("ch2", "ch3"): here = 'HERE = os.path.dirname(os.path.abspath(__file__)); CH1 = os.environ.get("CH1", os.path.join(os.path.dirname(HERE), "ch1")); sys.path.insert(0, CH1)\n'
    elif p == "ch4": here = 'HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("FONTS", os.path.join(HERE, "fonts"))\nCH1 = os.environ.get("CH1", os.path.join(os.path.dirname(HERE), "ch1")); sys.path.insert(0, CH1)\n'
    else: here = 'HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("FONTS", os.path.join(HERE, "fonts"))\nCH1 = os.environ.get("CH1", os.path.join(HERE, "ch1") if os.path.isdir(os.path.join(HERE, "ch1")) else os.path.join(os.path.dirname(HERE), "ch1")); sys.path.insert(0, CH1)\n'
    return ('import json, math, os, random, subprocess, sys\nimport numpy as np\n' + here + f'import ch1 as K\nfrom anim15 import *\nfrom identity import {m}\n'
            + ("from calc8 import *\n" if p == "ch8" else "") + 'FPS = int(os.environ.get("FPS", "60"))\n' + load + "\n" + scr + WT_LONG)

def new_head(p):
    m = MARKS.get(p, MARKS0); t = "WT, CS, CE, DUR = film.timing(); FPS = film.FPS\n"
    if p == "co": return ("import json, math, os, subprocess, sys\nimport numpy as np\nfrom waltkit.rig import *\nfrom waltkit.film import Film\n"
                          'film = Film(__file__, tail=None, lead=0.08, strip=".,?!", subs="words", span=True)   # the cold open: no `show`, WT 0.08 s early, scenes get t0, t1\n' + t)
    if p == "short1": return ("import json, math, os, subprocess, sys\nimport numpy as np\nfrom waltkit.scene import *\n"
                              'film = Film(__file__, layout="short", tail=None)                                     # 9:16; CUES / SCRIPT from the environment, as before\n' + t + "VW, VH = film.VW, film.VH\n")
    return ("import json, math, os, random, subprocess, sys\nimport numpy as np\n" + ("" if p == "ch1" else "from episodes.paycheck.shared import ch1 as K\n")
            + f"from waltkit.scene import *\nfrom waltkit.marks import {m}\n" + ("from episodes.paycheck.ch8.calc8 import *\n" if p == "ch8" else "")
            + "film = Film(__file__)\n" + t)

TAIL_GONE = {"chips", "_chunks", "subtitle", "render", "frame", "wrap", "_norm"}
def convert(p):
    src = open(os.path.join(B, p, FILM.get(p, p + ".py"))).read(); lines = src.splitlines(True); tree = ast.parse(src)
    # head
    oh = old_head(p); assert src.count(oh) == 1, f"{p}: the old head is not the expected text"; src2 = src.replace(oh, new_head(p))
    if p == "short1":
        o = "from walt2 import _moved\n"; assert src2.count(o) == 1; src2 = src2.replace(o, "from waltkit.rig2 import _moved\n")
    # tail: everything from the first moved function to the end
    tree2 = ast.parse(src2); body = tree2.body; L2 = src2.splitlines(True)
    first = next(i for i, n in enumerate(body) if isinstance(n, ast.FunctionDef) and n.name in ("chips", "wrap"))
    keep_pre, kept, events_src, gone = L2[:body[first].lineno - 1], [], None, []
    for n in body[first:]:
        seg = "".join(L2[n.lineno - 1:n.end_lineno])
        if isinstance(n, ast.FunctionDef) and n.name in TAIL_GONE: gone.append(n.name)
        elif isinstance(n, ast.Assign) and ast.unparse(n) in ("_norm = K._norm", "CHUNKS = _chunks()", "SUB = (-1 / 240, 0.0, 1 / 240)"): gone.append(ast.unparse(n))
        elif isinstance(n, ast.FunctionDef) and n.name == "events": events_src = seg
        elif isinstance(n, ast.If) and "__main__" in ast.unparse(n.test):
            x = n.body[-1]
            while isinstance(x, ast.If) and "'events'" not in ast.unparse(x.test): x = x.orelse[0]
            if events_src is None:
                ev = "".join(L2[x.body[0].lineno - 1:x.body[-1].end_lineno]); last = L2[x.body[-1].lineno - 1]
                assert last.strip() == 'json.dump(sorted(E_), open(os.path.join(HERE, "events.json"), "w")); print(len(E_), "events", round(len(E_) / DUR, 2), "per s")', last
                ev = ev[:len(ev) - len(last)]; events_src = "def events():\n" + textwrap.indent(textwrap.dedent(ev), "    ") + "    return E_\n"
            else: assert "E_ = events(); json.dump(E_, open(os.path.join(HERE, \"events.json\"), \"w\"))" in ast.unparse(x) or "events()" in ast.unparse(x)
            gone.append("if __name__ == '__main__': ...")
        elif p == "co" and ast.unparse(n).startswith(("DIGITS = ", "for _o in CHUNKS", "for _i in range(len(CHUNKS) - 1)", "assert sum((o[2].count('$10,000')")): kept.append(seg)
        else: raise SystemExit(f"{p}: unexpected statement in the tail at line {n.lineno}: {ast.unparse(n)[:100]}")
    zoom = any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ZOOM" for t in n.targets) for n in body[:first])
    reg = f"film.scenes(CUT, SCENES{', ZOOM' if zoom else ''}); film.chips(CHIPS)" + ("; film.short(cam, title_card, end_plate, HOOK_TAG)" if p == "short1" else "")
    tail = ("# ================================================================== registered with the film (chips, subtitles, render: waltkit/film.py)\n"
            + reg + "\nCHUNKS, render, frame = film.CHUNKS, film.render, film.frame\n" + "".join(kept) + "\n" + events_src
            + '\nif __name__ == "__main__": film.cli(events)\n')
    out = "".join(keep_pre).rstrip("\n") + "\n\n" + tail
    d = os.path.join(EP, p); os.makedirs(d, exist_ok=True); open(os.path.join(d, "scenes.py"), "w").write(out)
    shutil.copy2(os.path.join(B, p, SCRIPT.get(p, f"script-{p}.json")), os.path.join(d, "script.json"))
    if p == "ch8": shutil.copy2(os.path.join(B, p, "calc8.py"), os.path.join(d, "calc8.py"))
    cfg = {"out": OUTN.get(p, f"walt-paycheck-{p}"), "align": ALIGN[p]}
    if p not in ("co", "ch1", "short1"): cfg["after"] = ["ch1"]
    open(os.path.join(d, "part.json"), "w").write(json.dumps(cfg) + "\n")
    print(f"{p}: head replaced, tail: removed {gone}" + (f", kept {len(kept)} statements (cold open: DIGITS)" if kept else "") + f" -> episodes/paycheck/{p}/  ({len(src)} -> {len(out)} bytes)")

if __name__ == "__main__":
    for p in sys.argv[1:]: convert(p)
