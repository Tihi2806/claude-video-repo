"""[waltkit.voice = tts_d.py, moved as it is (Phase 1): the run is main(script, out); models from paths.MODELS; voice.wav and cues.json go to `out`.
usage: python3 -m waltkit.voice script.json [out folder, default: here]]
Walt voice D: Kokoro am_puck + am_fenrir 50/50, per cue, trimmed, joined with a fixed gap, then intonation x1.35 (Praat) on the whole track.
Writes voice.wav and cues.json (cue and estimated word times; widening does not move word timing).
usage: python3 tts_d.py [script.json]"""
import json, sys, re, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
import parselmouth
from parselmouth.praat import call
from . import paths as _paths
SR, WIDEN = 24000, 1.35

def trim(x, sr, thr=0.012, pad=0.03):
    e = np.abs(x); w = int(sr * 0.01); env = np.convolve(e, np.ones(w) / w, "same"); idx = np.where(env > thr)[0]
    a, b = max(0, idx[0] - int(pad * sr)), min(len(x), idx[-1] + int(pad * sr)); return x[a:b]

def words_est(text, t0, t1, x, sr):
    toks = text.split(); groups, cur = [], []
    for w in toks:
        cur.append(w)
        if w[-1] in ",.?!": groups.append(cur); cur = []
    if cur: groups.append(cur)
    w = int(sr * 0.02); env = np.convolve(np.abs(x), np.ones(w) / w, "same"); quiet = env < 0.01
    runs, i = [], 0
    while i < len(x):
        if quiet[i]:
            j = i
            while j < len(x) and quiet[j]: j += 1
            if (j - i) / sr > 0.09 and i > 0.1 * sr and j < len(x) - 0.1 * sr: runs.append((i / sr, j / sr))
            i = j
        else: i += 1
    runs = sorted(sorted(runs, key=lambda r: r[0] - r[1])[:len(groups) - 1])
    if len(runs) < len(groups) - 1: groups, runs = [toks], []
    edges = [0.0] + [v for r in runs for v in r] + [len(x) / sr]; out = []
    for gi, g in enumerate(groups):
        a, b = edges[2 * gi], edges[2 * gi + 1]; wt = [len(re.sub(r"[^a-z]", "", q.lower())) + 1.5 for q in g]; tot = sum(wt); c = a
        for q, ww in zip(g, wt):
            d = (b - a) * ww / tot; out.append({"text": q, "start": round(t0 + c, 3), "end": round(t0 + c + d, 3)}); c += d
    return out

def widen(y, sr, f=WIDEN):
    snd = parselmouth.Sound(y.astype(np.float64), sampling_frequency=sr)
    m = call(snd, "To Manipulation", 0.01, 60, 350); pt = call(m, "Extract pitch tier")
    n = call(pt, "Get number of points"); vals = [call(pt, "Get value at index", i + 1) for i in range(n)]; med = float(np.median(vals))
    call(pt, "Formula", f"{med} * (self / {med}) ^ {f}"); call([m, pt], "Replace pitch tier")
    out = call(m, "Get resynthesis (overlap-add)"); return out.values[0].astype(np.float32), med

def main(script, out):
    S = json.load(open(script))
    k = Kokoro(os.path.join(_paths.MODELS, "kokoro-v1.0.onnx"), os.path.join(_paths.MODELS, "voices-v1.0.bin"))
    LEAD, GAP = S.get("lead", 0.30), S["gap"]
    STYLE = (k.get_voice_style("am_puck") + k.get_voice_style("am_fenrir")) / 2
    parts, cues, t = [np.zeros(int(LEAD * SR), dtype=np.float32)], [], LEAD
    for c in S["cues"]:
        x, sr = k.create(c["text"], voice=STYLE, speed=S["speed"], lang="en-us"); assert sr == SR
        x = trim(x.astype(np.float32), sr); d = len(x) / sr
        cues.append({"id": c["id"], "text": c["text"], "start": round(t, 3), "end": round(t + d, 3), "words": words_est(c["text"], t, t + d, x, sr)})
        g = c.get("gap", GAP); parts += [x, np.zeros(int(g * SR), dtype=np.float32)]; t += d + g
    parts.append(np.zeros(int(S.get("tail", 2.0) * SR), dtype=np.float32)); y = np.concatenate(parts)
    y2, med = widen(y, SR); y2 = y2[:len(y)]; y2 = np.pad(y2, (0, len(y) - len(y2)))
    sf.write(os.path.join(out, "voice.wav"), y2, SR)
    nw = sum(len(c["text"].split()) for c in S["cues"]); speech = sum(c["end"] - c["start"] for c in cues)
    json.dump({"duration": round(len(y) / SR, 3), "cues": cues}, open(os.path.join(out, "cues.json"), "w"), indent=1)
    print(f"median pitch {med:.0f} Hz | words {nw}  duration {len(y)/SR:.2f}s  speech {speech:.2f}s  {nw/speech:.2f} w/s in speech, {nw/(len(y)/SR):.2f} overall")
    for c in cues: print(c["id"], c["start"], c["end"], round(c["end"] - c["start"], 2), " | ", " ".join(f"{w['text']}@{w['start']}" for w in c["words"]))

if __name__ == "__main__": main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.getcwd())
