"""Measurement only (not part of the kit): forced alignment of voice.wav per cue with pocketsphinx,
compared with the kit's estimated word times in cues.json. Prints words whose start differs by 4 ticks or more."""
import json, sys, re, numpy as np, soundfile as sf
from scipy import signal
from pocketsphinx import Decoder, get_model_path
import os
D = json.load(open("cues.json")); a, sr = sf.read("voice.wav"); a = a if a.ndim == 1 else a.mean(1)
mp = get_model_path()
dec = Decoder(hmm=os.path.join(mp, "en-us", "en-us"), dict=os.path.join(mp, "en-us", "cmudict-en-us.dict"), loglevel="FATAL", samprate=16000)
out = {}
for c in D["cues"]:
    s0 = max(0, c["start"] - 0.04); s1 = c["end"] + 0.04
    x = a[int(s0 * sr):int(s1 * sr)]; x = signal.resample_poly(x, 16000, sr)
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
    words = [re.sub(r"[^a-z']", "", w.lower()).replace("grandchild's", "grandchild") for w in c["text"].split()]
    try:
        dec.set_align_text(" ".join(words)); dec.start_utt(); dec.process_raw(pcm, full_utt=True); dec.end_utt()
        segs = [(s.word, s.start_frame / 100 + s0) for s in dec.seg() if s.word not in ("<sil>", "(NULL)", "<s>", "</s>")]
    except Exception as e:
        print(c["id"], "ALIGN FAILED", e); continue
    if len(segs) != len(words): print(c["id"], "count mismatch", len(segs), len(words)); continue
    line = []
    for w, (sw, t) in zip(c["words"], segs):
        d = round(t * 30) - round(w["start"] * 30)
        line.append("%s%s%+d" % (w["text"], "!" if abs(d) >= 4 else "", d))
        out.setdefault(c["id"], []).append(dict(text=w["text"], est=w["start"], meas=round(t, 3)))
    print(c["id"], "matched" if c.get("matched") else "ESTIMATED", " ".join(line))
json.dump(out, open("align_check.json", "w"), indent=1)
