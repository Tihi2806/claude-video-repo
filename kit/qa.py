"""Checks on a finished film. usage (in the film folder): python3 $KIT/qa.py out/final.mp4
Prints the specs, loudness, frozen stretches and silent stretches, and writes contact sheets out/cs0.jpg, cs1.jpg ...
(one frame per second, 27 per sheet). The sheets MUST be looked at before the film is sent: the numbers cannot see
two labels on top of each other, a figure cut by the frame edge, or a card hidden behind a character."""
import json, os, subprocess, sys
import numpy as np

vid = sys.argv[1]; out = os.path.dirname(vid) or "."
run = lambda *a: subprocess.run(a, capture_output=True, text=True)
pr = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", vid).stdout)
v = next(s for s in pr["streams"] if s["codec_type"] == "video"); dur = float(pr["format"]["duration"])
print("SPECS %sx%s %s fps, %s frames, %.2f s, audio: %s" % (v["width"], v["height"], v["r_frame_rate"], v.get("nb_frames"), dur, any(s["codec_type"] == "audio" for s in pr["streams"])))
ok = v["width"] == 1080 and v["height"] == 1920 and v["r_frame_rate"] == "60/1" and 45 <= dur <= 58
e = run("ffmpeg", "-hide_banner", "-nostats", "-i", vid, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
tail = e[e.rfind("Summary:"):]; I = float(tail.split("I:")[1].split("LUFS")[0]); P = float(tail.split("Peak:")[1].split("dBFS")[0])
print("LOUDNESS %.1f LUFS, true peak %.1f dBFS (target -15.5 +/- 0.7, peak under -1)" % (I, P)); ok &= -16.2 <= I <= -14.8 and P < -1
w, h = 108, 192
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32) / 255
diff = np.abs(np.diff(F, axis=0)).mean((1, 2)) * 100; fz = []; rs = None
for i, d in enumerate(diff):
    if d < 0.01: rs = i if rs is None else rs
    else:
        if rs is not None and i - rs >= 24: fz.append((rs, i))
        rs = None
print("FROZEN stretches of 0.4 s or more (frames):", fz or "none"); ok &= not fz
if os.path.exists("events.json"):
    D = json.load(open("events.json")); ts = [0] + sorted(x["t"] for x in D["events"]) + [D["duration"]]
    gaps = [(round(a, 1), round(b - a, 1)) for a, b in zip(ts, ts[1:]) if b - a > 1.5]
    print("SOUND events %d, stations %d (one every %.1f s); stretches over 1.5 s with no effect (start, length): %s" % (len(D["events"]), len(D["stations"]), dur / len(D["stations"]), gaps or "none"))
n = len(F); per = 27 * 60
for k in range((n + per - 1) // per):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-vf", "select='not(mod(n-30\\,60))*gte(n\\,%d)*lt(n\\,%d)',scale=176:-2,tile=9x3" % (k * per, (k + 1) * per), "-frames:v", "1", "-q:v", "3", "%s/cs%d.jpg" % (out, k)], check=True)
    print("contact sheet %s/cs%d.jpg" % (out, k))
print("NUMBERS", "PASS" if ok else "FAIL", "- now look at the contact sheets")
