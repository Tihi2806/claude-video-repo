"""[waltkit.align = paycheck-ch1/align_fix.py and its copies align_fix4/5/8 (Phase 1). The copies differed only in the words they
replace before aligning; that list is now the part's data (part.json "align"), applied in order, as the copies chained .replace().
usage (in the part's build folder): python3 -m waltkit.align part.json [cues.est.json] [cues.json] [voice.wav]]
[Phase 2e: always starts from the estimates (cues.est.json, written once by the voice phase) and writes cues.json; it no longer copies
cues.json to cues.est.json by file time, which let a second run take measured times as estimates (finding 5 of the Phase 1 review).]
Replace the estimated word times in cues.json with measured ones (pocketsphinx forced alignment), where a word aligns.
Keeps the estimate for a word that does not align. Writes cues.json in place (the estimates are saved once as cues.est.json).
usage: python3 align_fix.py [cues.json] [voice.wav]"""
import json, re, subprocess, sys, wave, os, shutil
from pocketsphinx import Decoder
def _sub(s, repl):
    for a, b in repl: s = s.replace(a, b)
    return s
def main(est, cues, voice, repl):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ar", "16000", "-ac", "1", "-sample_fmt", "s16", "_v16.wav"], check=True)
    w = wave.open("_v16.wav"); pcm = w.readframes(w.getnframes()); sr = 16000; D = json.load(open(est)); n = tot = 0; worst = 0.0
    for cu in D["cues"]:
        a, b = max(0, cu["start"] - 0.15), cu["end"] + 0.15; seg = pcm[int(a * sr) * 2:int(b * sr) * 2]; tot += len(cu["words"])
        text = _sub(re.sub(r"[^a-z' ]", "", cu["text"].lower().replace("-", " ")).strip(), repl)   # "walt's" is not in the dictionary; "waltz" sounds the same
        try:
            dec = Decoder(samprate=sr, loglevel="FATAL"); dec.set_align_text(text); dec.start_utt(); dec.process_raw(seg, full_utt=True); dec.end_utt()
            segs = [(re.sub(r"\(\d+\)", "", s.word), a + s.start_frame / 100.0) for s in dec.seg() if not s.word.startswith("<") and s.word != "(NULL)"]
        except Exception as e:
            print(cu["id"], "ALIGN FAILED:", e); continue
        j = 0
        for x in cu["words"]:
            wt = _sub(re.sub(r"[^a-z']", "", x["text"].lower().split("-")[0]), repl)
            while j < len(segs) and segs[j][0] != wt: j += 1
            if j < len(segs):
                m = round(segs[j][1], 3); d = m - x["start"]; worst = max(worst, abs(d))
                if abs(d) > 0.2: print(f"  {cu['id']:>4} {wt:<12} estimate {x['start']:6.2f} -> measured {m:6.2f}  {d:+.2f}")
                x["start"] = m; n += 1; j += 1
    json.dump(D, open(cues, "w"), indent=1); print(f"measured {n} of {tot} words | worst correction {worst:.2f} s")

if __name__ == "__main__":
    import json as _json
    _a = sys.argv[1:] + ["cues.est.json", "cues.json", "voice.wav"][len(sys.argv) - 2:]
    main(_a[1], _a[2], _a[3], [tuple(p) for p in _json.load(open(_a[0]))["align"]])
