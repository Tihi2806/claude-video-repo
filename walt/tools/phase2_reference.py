"""Phase 2e: the episode's references, made once from what was measured (not from a new build):
  episodes/paycheck/reference/mac.json    paycheck/ref/reference-mac.json (8.12.2026, old code) + the MD5 changed in 2a (paycheck/phase2/2a.txt)
                                          + the joined film of 2b (paycheck/phase2/join-mac.json) + the history of every change
  episodes/paycheck/reference/cloud.json  the approved cloud files of 6.12.2026 (paycheck-join-notes.md): the parts' films and the joined film
usage: python3 tools/phase2_reference.py"""
import json, os, re
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(W, "episodes", "paycheck", "reference"); os.makedirs(D, exist_ok=True)
old = json.load(open(os.path.join(W, "paycheck", "ref", "reference-mac.json")))
OUT = {p: json.load(open(os.path.join(W, "episodes", "paycheck", p, "part.json")))["out"] for p in old["parts"]}
parts = {}
for p, r in old["parts"].items():
    parts[p] = {"voice.wav": r["voice.wav"], "cues.json": r["cues.json"], "events.json": r["events.json"], "out/mix.wav": r["mix.wav"],
                "out/c0.mp4": r["c0.mp4"], "out/c1.mp4": r["c1.mp4"], "out/pic.mp4": r["pic.mp4"], f"out/{OUT[p]}.mp4": r[f"film:{OUT[p]}.mp4"],
                "frames": r["frames"], "seconds": r["seconds"], "raw_every_10th": r["raw_every_10th"], "largest_step": r["max_frame_step"]}
changed = {}
for line in open(os.path.join(W, "paycheck", "phase2", "2a.txt")):
    f = [x.strip() for x in line.split("|")]; p = f[0]
    if p not in parts: continue
    for x in f[1:]:
        m = re.match(r"(\S+\.mp4) NOVO ([0-9a-f]{32})$", x)
        if m:
            k = "out/" + m.group(1); changed.setdefault(p, {})[k] = [parts[p][k], m.group(2)]; parts[p][k] = m.group(2); parts[p]["largest_step"] = 1.0
assert sorted(changed) == ["ch1", "ch2", "ch3", "ch5", "ch7"] and all(len(v) == 2 for v in changed.values()), changed
J = json.load(open(os.path.join(W, "paycheck", "phase2", "join-mac.json")))
join = {f"final/{J['film']}": J["md5"], "final/pic_all.mp4": J["pic_all"], "final/mix_all.wav": J["mix_all"], "frames": J["frames"], "seconds": J["seconds"],
        "largest_step": J["largest_step"], "copied_packets_same": J["copied_packets_same"], "head_frames_decoded_same": J["head_frames_decoded_same"],
        "starts": {q["folder"]: q["start"] for q in J["parts"]}}
env = {"name": "mac", "arch": "aarch64", "os": old["env"]["os"], "ffmpeg": "4.4.2-0ubuntu0.22.04.1", "x264": old["env"]["x264"], "x264_threads": "6",
       "cores": "4 when made; since Phase 2d the bytes do not depend on them (x264 threads written in the command)", "python": "3.13.18",
       "skia-python": "144.1", "numpy": "2.5.3", "kokoro-onnx": "0.6.1", "onnxruntime": "1.29.0", "picture_parts": 2}
mac = {"episode": "paycheck", "env": env, "made": "2026-12-08",
       "what": "Mac (desktop app Linux VM) reference of The Anatomy of a Paycheck: every layer of every part and the joined film. Valid only in this environment.",
       "from": "paycheck/ref/reference-mac.json (8.12.2026, pre-waltkit code; Phase 1: waltkit gives the same bytes) + Phase 2 (below)",
       "inputs_of_8_12": old["inputs"], "parts": parts, "join": join,
       "history": [
        {"date": "2026-12-08", "phase": "1", "what": "reference made with the pre-waltkit code; waltkit (Phase 1) gives the same MD5 for every layer of all 10 parts", "changed": {}},
        {"date": "2026-12-08", "phase": "2a", "what": "a \"duration\" line per file in the concat list of the picture parts",
         "why": "ffmpeg 4.4.2 rounds a file's length to 1 ms in concat: the second picture part started 0.3-0.7 ms late (largest step 1.039 / 1.020 frames). Now 1.000. Video packets and decoded frames 100 % the same, sound in the film the same; only the frame times of the second picture part changed",
         "changed": changed},
        {"date": "2026-12-08", "phase": "2b", "what": "walt join: the first joined film on the Mac (new: duration lines, checks of frames, frame times, copied packets, head frames)",
         "why": "the old join failed its own check on the Mac (ffmpeg 4.4.2); the joined film was not part of the reference", "changed": {"join": {f"final/{J['film']}": [None, J["md5"]]}}},
        {"date": "2026-12-08", "phase": "2c", "what": "render in steps inside walt build (chosen by WALT_BUDGET); picture parts of new episodes at most 2400 frames; paycheck stays on 2 (CEO 8.12.2026)", "changed": {}},
        {"date": "2026-12-08", "phase": "2d", "what": "-threads 6 in every x264 command on the Mac (what x264 chose by itself on 4 cores; the same bytes on 1, 2, 3 and 4 cores)", "changed": {}},
        {"date": "2026-12-08", "phase": "2e", "what": "build.json (every input incl. environment variables, fonts, both models, the environment; outputs checked), align always from cues.est.json, walt verify, walt approve, this reference",
         "why": "findings 4 and 5 of the Phase 1 review", "proof": "all 10 parts built from zero with the final Phase 2 code on the Mac, then walt join: 83/83 MD5 as in this reference", "changed": {}}],
       "approved": [],
       "published": "The published film is the cloud build approved 6.12.2026 (reference/cloud.json). The Mac files are a reference: the same drawn frames (raw hash), another encoder."}
json.dump(mac, open(os.path.join(D, "mac.json"), "w"), indent=1, ensure_ascii=False)
films = {"co": "ab67e5690895468d33262077c85da333", "ch1": "48d0dc146c65f923d93a73f6af1965c4", "ch2": "7a4241043a3d47884f4975a2bb0b776c", "ch3": "14b586474d4cbb40dd85b0ea3f40fbb4",
         "ch4": "f6ef3f42e4524ae4dee72f49fb1c8b21", "ch5": "9089cf5a4beeece9c3112c91208576b3", "ch6": "86a030380a6fb25286b2e921ded3316c", "ch7": "cbb78fa16f5b041d1ba9b60a70008656",
         "ch8": "94325677ad6dd1d22272dca5801d1956", "short1": "6d61a68eb75c6dd4f7f14184d9352541"}
cparts = {p: {f"out/{OUT[p]}.mp4": h} for p, h in films.items()}
cloud = {"episode": "paycheck", "env": {"name": "cloud", "arch": "x86_64", "ffmpeg": "6.1.1", "x264_threads": "auto (the cores of the 6.12.2026 container were not recorded)", "picture_parts": 2},
         "made": "2026-12-08", "from": "claude/walt-cartoon/paycheck-join-notes.md (6.12.2026); Phase 1 rebuilt all 10 films in the cloud with waltkit: the same MD5",
         "what": "the approved cloud files: only the parts' films and the joined film were written down then (no other layers)",
         "parts": cparts, "join": {"final/walt-anatomy-of-a-paycheck.mp4": "aeb7069b873c2bb473fba028a78897b8", "frames": 36837},
         "history": [{"date": "2026-12-08", "phase": "2", "what": "not rebuilt in the cloud after Phase 2. Checked: a \"duration\" line gives the same concat bytes in ffmpeg 6.1.1 (synthetic, 1622 + 1622 frames); x264 threads stay as before in the cloud", "changed": {}}],
         "approved": [{"what": "paycheck", "date": "2026-12-06 14:26", "by": "CEO", "sentence": "Sasvim okej video, biće publishovan, ajmo dalje",
                       "md5": {"final/walt-anatomy-of-a-paycheck.mp4": "aeb7069b873c2bb473fba028a78897b8", **{f"{p}/out/{OUT[p]}.mp4": h for p, h in films.items() if p != "short1"}},
                       "note": "Short #1 v5 was sent with it; the CEO did not mention it separately"}]}
json.dump(cloud, open(os.path.join(D, "cloud.json"), "w"), indent=1, ensure_ascii=False)
print("mac.json", len(parts), "parts, changed in 2a:", {p: list(v) for p, v in changed.items()}); print("cloud.json", len(cparts), "films")
