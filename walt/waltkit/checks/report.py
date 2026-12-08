"""walt check <episode>/<part> [--raw]: every check of a built part in one report (Phase 3c). Reads only; writes nothing into the build.
  build      is every phase up to date (walt build --dry)
  verify     the files against the episode's reference for this environment (when the part is in it)
  align      word times: order, no empty or overlapping words, how many the measurement moved from the estimate
  loudness   out/mix.wav: integrated -15 LUFS (+-0.5), true peak at most -1.0 dBFS
  motion     still stretches of 1.0 s or more in the film (share of pixels that change, per 0.25 s, below 0.06 %)
  cuts       beats less than 0.15 s before a cut; Track / arm moves that cross a cut; blinks that run into one
  labels     chips and subtitles fit the frame; chips that overlap in time
  figures    every number on screen (script `show`, chips) is a figure of episodes/<ep>/figures.py (or its declared round figure)
  frames     the hash of every 10th raw frame (rawhash.txt; the frame hashes joined, as raw_every_10th) against the reference; --raw draws them again first (into /tmp, not the build)
A check that could not run says "skipped" and why; it never says ok. Exit 1 if anything FAILS."""
import hashlib, importlib, json, os, re, subprocess, sys, tempfile
import numpy as np
from .. import paths
from ..build import Part, PHASES, md5

def row(name, state, detail=""): return (name, state, detail)

def c_build(P):
    w = [(ph, P.why(ph)) for ph in PHASES]; run = [f"{ph}: {why}" for ph, why in w if why]
    return row("build", "ok" if not run else "WARN", "every phase up to date" if not run else "; ".join(run[:3]) + (" ..." if len(run) > 3 else ""))
def c_verify(P):
    from .. import verify as V
    p = V.ref_path(P.ep)
    if not os.path.exists(p): return row("verify", "skipped", f"no reference for this environment ({os.path.relpath(p, paths.ROOT)})")
    R = json.load(open(p))
    if P.name not in R["parts"]: return row("verify", "skipped", "the part is not in the reference yet")
    bad, _ = V.verify(P.ep, [P.name], quiet=True); n = len(V.layers(R["parts"][P.name]))
    return row("verify", "ok" if not bad else "FAIL", f"{n - bad}/{n} layers as {os.path.basename(p)}")
def c_align(P):
    f, e = os.path.join(P.out, "cues.json"), os.path.join(P.out, "cues.est.json")
    if not os.path.exists(f): return row("align", "skipped", "no cues.json")
    D = json.load(open(f)); E_ = json.load(open(e)) if os.path.exists(e) else None; ws = [w for c in D["cues"] for w in c["words"]]; bad = []
    zero = [f"{c['id']} '{w['text']}'" for c in D["cues"] for w in c["words"] if w["end"] <= w["start"]]      # the measurement gave a word no length: WARN
    for a, b in zip(ws, ws[1:]):
        if b["start"] < a["start"] - 1e-6: bad.append(f"'{b['text']}' starts before '{a['text']}'")
    for a, b in zip(D["cues"], D["cues"][1:]):
        if b["start"] < a["end"] - 1e-6: bad.append(f"{b['id']} starts before {a['id']} ends")
    moved = ""
    if E_:
        we = [w for c in E_["cues"] for w in c["words"]]
        if len(we) == len(ws): d = [abs(a["start"] - b["start"]) for a, b in zip(ws, we)]; moved = f" · align moved {sum(x > 0.02 for x in d)} words (largest {max(d):.2f} s)"
    if P.cfg.get("align") is None: moved = " · not measured (part.json align: null): estimates"
    if zero: moved += f" · words with no length: {', '.join(zero[:3])}"
    return row("align", "FAIL" if bad else ("WARN" if zero else "ok"), (", ".join(bad[:3]) if bad else f"{len(ws)} words in {len(D['cues'])} cues in order") + moved)
def c_loud(P):
    f = os.path.join(P.out, "out", "mix.wav")
    if not os.path.exists(f): return row("loudness", "skipped", "no out/mix.wav")
    r = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]); ok = abs(I + 15) <= 0.5 and pk <= -1.0
    return row("loudness", "ok" if ok else "FAIL", f"{I:.1f} LUFS, true peak {pk:.1f} dBFS (want -15 +-0.5, at most -1.0)")
def c_motion(P):
    f = os.path.join(P.out, "out", P.cfg["out"] + ".mp4")
    if not os.path.exists(f): return row("motion", "skipped", "no film")
    w, h = 480, 270; hh = int(h * 0.85)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v:0", "-vf", f"scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); prev, moved = None, []
    while True:
        b = p.stdout.read(w * h)
        if len(b) < w * h: break
        fr = np.frombuffer(b, np.uint8).reshape(h, w)[:hh].astype(np.int16)
        if prev is not None: moved.append((np.abs(fr - prev) > 12).mean() * 100)
        prev = fr
    p.wait(); moved = np.array(moved); bins = np.array([moved[i:i + 15].mean() for i in range(0, len(moved), 15)]); idle = bins < 0.06; out, i = [], 0
    while i < len(idle):
        if idle[i]:
            j = i
            while j < len(idle) and idle[j]: j += 1
            if (j - i) * 0.25 >= 1.0: out.append((i * 0.25, j * 0.25))
            i = j
        else: i += 1
    det = f"{len(moved) + 1} frames · still >= 1.0 s: {len(out)}" + (" (" + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in out[:4]) + (" ..." if len(out) > 4 else "") + ")" if out else "")
    return row("motion", "WARN" if out else "ok", det)
def c_cuts(m):
    from ..anim import Track, Actor
    C = list(m.film.CUT) if hasattr(m, "film") else list(getattr(m, "CUT", []))
    if len(C) < 3: return row("cuts", "ok", "one scene: no cuts to check")
    inner = C[1:-1]; near, cross, blink = [], [], []
    for k, v in vars(m).items():
        if re.match(r"T[A-Z0-9_]*$", k) and isinstance(v, (int, float)) and not isinstance(v, bool) and any(0 < c - v < 0.15 for c in inner): near.append(f"{k} {v:.2f}")
    def scan(nm, tr):
        for (t0, val, dur, ez, arc) in tr.keys:
            if dur >= 0.05 and any(t0 < c - 1e-6 and t0 + dur > c + 0.03 for c in inner): cross.append(f"{nm} {t0:.2f}+{dur:.2f}")
    for k, v in vars(m).items():
        if isinstance(v, Track): scan(k, v)
        if isinstance(v, Actor):
            for nm in ("AL", "AR", "look", "turn", "brow"): scan(f"{k}.{nm}", getattr(v, nm))
            for g, tr in v.G.items(): scan(f"{k}.G[{g}]", tr)
            blink += [f"{k} {b:.2f}" for b in v.blinks if any(c - 0.2 < b < c for c in inner)]
    n = len(near) + len(cross) + len(blink); det = f"{len(inner)} cuts · beats < 0.15 s before a cut: {len(near)} · moves across a cut: {len(cross)} · blinks into a cut: {len(blink)}"
    if n: det += " (" + ", ".join((near + cross + blink)[:4]) + (" ..." if n > 4 else "") + ")"
    return row("cuts", "WARN" if n else "ok", det)
def c_labels(m):
    from ..draw import text, W
    f = m.film
    if f.layout != "long": return row("labels", "skipped", "Short layout: wrap() fits its lines itself")
    wide = [txt for a, b, txt, *s in f.CHIPS if text(txt, 25, "#000000", 700).width() + 44 > W - 100]
    subs = [s for a, b, s, _ in (f.CHUNKS or []) if text(s, 46, "#000000", 700).width() + 68 > W - 160]
    ch = sorted((a, b) for a, b, *_ in f.CHIPS); over = sum(1 for (a, b), (c, d) in zip(ch, ch[1:]) if c < b - 1e-6)
    bad = len(wide) + len(subs) + over; det = f"{len(f.CHIPS)} chips, {len(f.CHUNKS or [])} subtitles · too wide: {len(wide) + len(subs)} · chips at the same time: {over}"
    if wide or subs: det += " (" + "; ".join((wide + subs)[:2]) + ")"
    return row("labels", "FAIL" if bad else "ok", det)
def c_figures(P, m):
    if not os.path.exists(os.path.join(paths.EPISODES, P.ep, "figures.py")): return row("figures", "skipped", f"no episodes/{P.ep}/figures.py")
    from ..facts import load
    from ..facts import NUM
    F = load(P.ep); miss = []; texts = [(c["id"], c.get("show", c["text"])) for c in json.load(open(os.path.join(P.src, "script.json")))["cues"]]
    texts += [(f"chip at {a:.1f} s", txt) for a, b, txt, *s in m.film.CHIPS]; n = sum(len(NUM.findall(x)) for _, x in texts)
    for w, x in texts: miss += [f"{w}: {y}" for y in F.numbers(x)]
    if not n: return row("figures", "skipped", "no numbers on screen (script show, chips): nothing to check")
    return row("figures", "FAIL" if miss else "ok", f"{n} numbers on screen, all figures" if not miss else f"{len(miss)} of {n} not figures: " + ", ".join(miss[:4]))
def c_frames(P, raw):
    from .. import verify as V
    f = os.path.join(P.out, "rawhash.txt"); p = V.ref_path(P.ep); ref = json.load(open(p))["parts"].get(P.name, {}).get("raw_every_10th") if os.path.exists(p) else None
    if raw:
        f = os.path.join(tempfile.mkdtemp(prefix="walt-check-"), "rawhash.txt")
        subprocess.run([sys.executable, "-m", "waltkit.checks.rawhash", f"{P.ep}/{P.name}", f, "4"], check=True, capture_output=True)
    if not os.path.exists(f): return row("frames", "skipped", "no rawhash.txt (walt check --raw draws it)")
    hs = [l.split()[1] for l in open(f) if l.strip()]; n = len(hs); h = hashlib.md5("".join(hs).encode()).hexdigest()   # as raw_every_10th: the frame hashes, joined
    if not ref: return row("frames", "skipped", f"{n} frames hashed ({h[:8]}), no reference to compare")
    return row("frames", "ok" if h == ref else "FAIL", f"{n} frames, {'the same as' if h == ref else 'NOT the same as'} the reference ({h[:8]})" + (" · drawn now" if raw else " · from the last rawhash"))

def main(a):
    ref = a[0]; raw = "--raw" in a; P = Part(ref); rows = [c_build(P), c_verify(P), c_align(P), c_loud(P), c_motion(P)]
    try:
        if paths.ROOT not in sys.path: sys.path.insert(0, paths.ROOT)
        m = importlib.import_module(P.module); rows += [c_cuts(m), c_labels(m), c_figures(P, m)]
    except Exception as e: rows += [row(x, "skipped", f"the part did not load: {type(e).__name__}: {e}") for x in ("cuts", "labels", "figures")]
    rows.append(c_frames(P, raw))
    print(f"walt check {ref}"); [print(f"  {n:<9} {s:<8} {d}") for n, s, d in rows]
    fail = [n for n, s, _ in rows if s == "FAIL"]; warn = [n for n, s, _ in rows if s == "WARN"]; skip = [n for n, s, _ in rows if s == "skipped"]
    print(("FAIL: " + ", ".join(fail)) if fail else f"no FAIL · {len(rows) - len(skip) - len(warn)} ok, {len(warn)} WARN, {len(skip)} skipped"); return 1 if fail else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
