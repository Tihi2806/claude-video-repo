"""Bring the raw voice to the locked pace. usage (in the film folder, after tts.py): python3 $KIT/fit.py
Reads voice_raw.wav + cues_raw.json, writes voice.wav + cues.json.
Locked pace: 3.612 words per second over the speech span (= 3.44 x 1.05, the CEO's "105 %" of 30.11.2026).
The tempo change keeps the pitch (ffmpeg atempo); every cue and word time is divided by the same factor,
so the picture, which is keyed to words, follows automatically."""
import json, os, subprocess

target = float(os.environ.get("TARGET_WPS", "3.612"))
D = json.load(open("cues_raw.json"))
W = [w for c in D["cues"] for w in c["words"]]
span = D["cues"][-1]["end"] - D["cues"][0]["start"]
wps = len(W) / span
fac = target / wps
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice_raw.wav", "-af", "atempo=%.4f" % fac, "-ar", "24000", "voice.wav"], check=True)
k = 1 / fac
D["duration"] *= k
for c in D["cues"]:
    c["start"] = round(c["start"] * k, 3); c["end"] = round(c["end"] * k, 3)
    for w in c["words"]:
        w["start"] = round(w["start"] * k, 3); w["end"] = round(w["end"] * k, 3)
json.dump(D, open("cues.json", "w"), indent=1)
unmatched = [c["id"] for c in D["cues"] if not c.get("matched", True)]
print("raw %.2f words/s -> tempo x%.3f -> %.2f words/s | %d words | film %.2f s | cues with estimated word times: %s"
      % (wps, fac, target, len(W), D["duration"], unmatched or "none"))
if not 45 <= D["duration"] <= 58: print("WARNING: film length is outside 45-58 s; change the script, not the pace")
