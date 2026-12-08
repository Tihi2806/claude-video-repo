"""Phase 1: build a variant of the old part folders and run rungs 1-3 against the baseline (paycheck/b).
  python3 phase1_ladder.py mk <variant> <kit: old|compat>      make paycheck/<variant>/<part>/ (same code as b/, kit files linked from kit/ or waltkit/compat/, fonts from the package)
  python3 phase1_ladder.py run <variant> <part ...> [--voice] [--no-raw]   (re)build voice (optional), events, sound, rawhash; then rungs 1-3 vs b/
  python3 phase1_ladder.py new <part ...> [--no-raw]           rungs 0-3: episodes/paycheck/<part> (built with walt) vs b/
Every result row: part | rung | isto / nije isto | detail. Written to paycheck/ladder/<variant>.md as well."""
import os, shutil, subprocess, sys, time
R = "/home/claude/walt" if not os.environ.get("WALT_ROOT") else os.environ["WALT_ROOT"]; P = os.path.join(R, "paycheck"); B = os.environ.get("WALT_BASE") or os.path.join(P, "b")
sys.path.insert(0, R); from waltkit.checks import ladder as L
FILM = {"co": "coldopen15.py", "ch5": "ch5r.py", "short1": "short1.py"}
def film(p): return FILM.get(p, p + ".py")
ALIGN = {"co": "align_fix.py", "ch1": "align_fix.py", "ch2": "align_fix.py", "ch3": "align_fix.py", "ch4": "align_fix4.py", "ch5": "align_fix5.py",
         "ch6": "align_fix6.py", "ch7": "align_fix7.py", "ch8": "align_fix8.py", "short1": None}
SCRIPT = {"co": "script-long.json", "ch5": "script-ch5r.json", "short1": "script-short.json"}
def script(p): return SCRIPT.get(p, f"script-{p}.json")
KIT = ["waltlib.py", "walt2.py", "walt15.py", "anim15.py", "tts_d.py", "sound.py", "identity.py"]
PARTS = ["co", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch7", "ch8", "short1"]

def mk(var, kit):
    for p in PARTS:
        s, d = os.path.join(B, p), os.path.join(P, var, p); os.makedirs(os.path.join(d, "out"), exist_ok=True)
        for f in os.listdir(s):
            fp = os.path.join(s, f)
            if os.path.islink(fp) or os.path.isdir(fp) or f.startswith(("raw", "logs")): continue
            shutil.copy2(fp, os.path.join(d, f))                                   # code, script, align copy, and the built voice/cues/events
        for f in KIT:
            t = os.path.join(d, f)
            if os.path.lexists(t): os.remove(t)
            os.symlink(os.path.join(R, "kit", f) if kit == "old" else os.path.join(R, "waltkit", "compat", f), t)
        for n, tgt in (("fonts", os.path.join(R, "waltkit", "assets", "fonts")), ("models", os.path.join(R, "models"))):
            t = os.path.join(d, n)
            if os.path.lexists(t): os.remove(t)
            os.symlink(tgt, t)
        shutil.copy2(os.path.join(B, p, "out", "mix.wav"), os.path.join(d, "out", "mix.wav"))
    print("made", var, "kit:", kit)

def sh(cmd, cwd): r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, env=dict(os.environ, FPS="60", HANDS="mitt"));  return r
def run(var, parts, voice, raw, rows):
    for p in parts:
        d = os.path.join(P, var, p); t0 = time.time()
        if voice:
            for f in ("cues.json", "voice.wav", "cues.est.json"):
                if os.path.exists(os.path.join(d, f)): os.remove(os.path.join(d, f))
            r = sh(f"python3 tts_d.py {script(p)}" + (f" && python3 {ALIGN[p]}" if ALIGN[p] else ""), d); assert r.returncode == 0, r.stderr[-2000:]
        r = sh(f"python3 {film(p)} events && python3 sound.py", d); assert r.returncode == 0, r.stderr[-2000:]
        v1, l1 = L.rung1(os.path.join(B, p, film(p)), os.path.join(d, film(p)))
        v2, l2 = L.rung2(os.path.join(B, p), d)
        if raw:
            r = subprocess.run([sys.executable, "-m", "waltkit.checks.rawhash", os.path.join(d, film(p)), os.path.join(d, "rawhash.txt"), "2"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=R, FPS="60", HANDS="mitt"))
            assert r.returncode == 0, r.stderr[-2000:]
            v3, l3 = L.rung3(os.path.join(B, p, "rawhash.txt"), os.path.join(d, "rawhash.txt"))
        else: v3, l3 = "—", ["  nije pušteno"]
        rows += [(p, "1 tajming", v1, l1), (p, "2 zvuk", v2, l2 if voice else l2 + ["  (glas nije ponovo pravljen: voice.wav i cues.json kopirani iz b/)"]), (p, "3 crtež", v3, l3)]
        print(f"{p}: 1 {v1} | 2 {v2} | 3 {v3}  ({time.time() - t0:.0f} s)", flush=True)

def new(parts, raw, rows, voice=True):
    for p in parts:
        t0 = time.time(); old = os.path.join(B, p, film(p)); newf = os.path.join(R, "episodes", "paycheck", p, "scenes.py"); lay = "short" if p == "short1" else "long"
        v0, l0 = L.rung0(old, newf, part=True, layout=lay); ve, le = L.rung0_events(old, newf)
        if ve != "isto": v0 = "nije isto"
        l0.append(f"  events: {ve} ({le})")
        ph = ["voice", "align", "events", "sound"] if voice else ["events", "sound"]
        r = subprocess.run([os.path.join(R, "walt"), "build", f"paycheck/{p}"] + ph, capture_output=True, text=True)
        if r.returncode: print(r.stdout[-1500:], r.stderr[-3000:]); raise SystemExit(f"{p}: walt build failed")
        nb = os.path.join(R, "build", "paycheck", p)
        v1, l1 = L.rung1(old, f"paycheck/{p}", old_py=os.environ.get("OLD_PY")); v2, l2 = L.rung2(os.path.join(B, p), nb)
        if raw:
            r = subprocess.run([os.path.join(R, "walt"), "rawhash", f"paycheck/{p}"], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]
            v3, l3 = L.rung3(os.path.join(B, p, "rawhash.txt"), os.path.join(nb, "rawhash.txt"))
        else: v3, l3 = "—", ["  nije pušteno"]
        rows += [(p, "0 tekst", v0, l0), (p, "1 tajming", v1, l1), (p, "2 zvuk", v2, l2), (p, "3 crtež", v3, l3)]
        print(f"{p}: 0 {v0} | 1 {v1} | 2 {v2} | 3 {v3}  ({time.time() - t0:.0f} s)", flush=True)

def step(p, what):
    """Mac (one call <= 45 s): the same rungs in steps. build PHASE... | raw | rungs (rungs writes paycheck/ladder/mac-<part>.md)"""
    old = os.path.join(B, p, film(p)); nb = os.path.join(R, "build", "paycheck", p)
    if what[0] == "build":
        r = subprocess.run([os.path.join(R, "walt"), "build", f"paycheck/{p}"] + what[1:], capture_output=True, text=True)
        print(r.stdout[-600:], r.stderr[-1500:] if r.returncode else ""); return
    if what[0] == "raw":
        r = subprocess.run([os.path.join(R, "walt"), "rawhash", f"paycheck/{p}", os.path.join(nb, "rawhash.txt"), what[1] if len(what) > 1 else "4"], capture_output=True, text=True)
        print(r.stdout[-300:], r.stderr[-1500:] if r.returncode else ""); return
    lay = "short" if p == "short1" else "long"; newf = os.path.join(R, "episodes", "paycheck", p, "scenes.py")
    v0, l0 = L.rung0(old, newf, part=True, layout=lay); ve, le = L.rung0_events(old, newf)
    if ve != "isto": v0 = "nije isto"
    l0.append(f"  events: {ve} ({le})")
    v1, l1 = L.rung1(old, f"paycheck/{p}", old_py=os.environ.get("OLD_PY")); v2, l2 = L.rung2(os.path.join(B, p), nb)
    v3, l3 = L.rung3(os.path.join(B, p, "rawhash.txt"), os.path.join(nb, "rawhash.txt"))
    rows = [(p, "0 tekst", v0, l0), (p, "1 tajming", v1, l1), (p, "2 zvuk", v2, l2), (p, "3 crtež", v3, l3)]
    report("mac-" + p, rows); print(f"{p}: 0 {v0} | 1 {v1} | 2 {v2} | 3 {v3}")

def report(name, rows):
    os.makedirs(os.path.join(P, "ladder"), exist_ok=True); out = [f"# {name}", "", "| Deo | Prečka | Ishod |", "|---|---|---|"]
    out += [f"| {p} | {r} | {v} |" for p, r, v, _ in rows] + ["", "## Detalji"]
    for p, r, v, ls in rows: out += [f"### {p} · {r}: {v}", "```"] + ls + ["```"]
    open(os.path.join(P, "ladder", name + ".md"), "w").write("\n".join(out) + "\n"); print("wrote", os.path.join(P, "ladder", name + ".md"))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "mk": mk(a[1], a[2])
    elif a[0] == "run":
        rows = []; run(a[1], [x for x in a[2:] if not x.startswith("--")], "--voice" in a, "--no-raw" not in a, rows); report(a[1] + "-" + time.strftime("%H%M"), rows)
    elif a[0] == "step": step(a[1], a[2:])
    elif a[0] == "new":
        rows = []; ps = [x for x in a[1:] if not x.startswith("--")]; new(ps, "--no-raw" not in a, rows, "--no-voice" not in a); report("new-" + "-".join(ps) + "-" + time.strftime("%H%M"), rows)
