"""waltkit.join: one episode's parts -> one film (Phase 2b; from paycheck-join/join.py, approved 6.12.2026, same picture and sound steps).
Picture: each part's out/pic.mp4. The frames up to the second keyframe of every part after the first are re-encoded with the same 0.12 s cream
flash the film has on every cut; the rest of each part is copied (the concat list enters the same file at that keyframe: "inpoint").
New in Phase 2: every entry of the concat list has a "duration" line (ffmpeg 4.4.2 rounds a file's length to 1 ms otherwise: uneven frame
times at the joins), and the checks: number of frames, even frame times, every copied packet the same bytes as in its part, every re-encoded
head frame decoding the same as its head file. (ffmpeg's concat puts the stream's SPS + PPS in front of the first packet of each head: 39 bytes,
the same parameter sets the stream already has; so those 8 packets are checked by their decoded frames, not by their bytes.)
Sound: each part's out/mix.wav, cut to the exact length of its picture, 4 ms in and out, joined, encoded once (AAC 192k).
The parts and the film's name come from episodes/<episode>/episode.json ("join": [[name, part], ...], "out").
join.json also keeps "inputs" (input_record: the join list, every part's out/pic.mp4 and out/mix.wav, join.py, checks/frames.py, FPS, the
encoder), so walt approve <episode> can tell that walt join would not run now (why) before a joined film goes into the reference (9.12.2026).
usage: python3 -m waltkit.join <episode>   -> build/<episode>/final/<out>.mp4, parts.json (start of every part), join.json (MD5, checks, inputs)"""
import hashlib, json, os, subprocess, sys, time
import numpy as np, soundfile as sf
from . import paths
from .checks import frames as FR
from .env import x264_threads
def _threads(): t = x264_threads(); return ["-threads", t] if t else []       # Phase 2d: Mac 6, elsewhere x264 chooses

CREAM = "0xF3EEE2"
def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def run(*a): print("$", " ".join(a[:6]), "...", flush=True); subprocess.run(list(a), check=True)
def decode_order(f):
    """[(pts seconds, keyframe)] in decode order (the order of the packets in the file)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout
    return [(float(l.split(",")[0]), "K" in l.split(",")[1]) for l in r.split("\n") if l]

JOIN_ENV = ("name", "ffmpeg", "x264_threads", "numpy", "soundfile")                     # what the re-encoded heads and the joined sound depend on
def input_record(episode):
    """everything walt join reads: the join list and the film's name, every part's out/pic.mp4 and out/mix.wav, the join code, FPS, the encoder"""
    from .build import md5 as md5_or_none
    from .env import fingerprint
    E = json.load(open(os.path.join(paths.EPISODES, episode, "episode.json"))); fp = fingerprint()
    r = {"join": E["join"], "out": E["out"], "env:FPS": os.environ.get("FPS", "60")}
    for _, d in E["join"]:
        for f in ("out/pic.mp4", "out/mix.wav"): r[f"{d}/{f}"] = md5_or_none(os.path.join(paths.build_dir(episode, d), f))
    for f in ("join.py", "checks/frames.py"): r[f"waltkit/{f}"] = md5_or_none(os.path.join(paths.ROOT, "waltkit", f))
    r.update({f"env.{e}": fp.get(e) for e in JOIN_ENV}); return r
def outputs(J): return {J["film"]: J["md5"], "pic_all.mp4": J["pic_all"], "mix_all.wav": J["mix_all"]}
def why(episode):
    """None when walt join <episode> would not run (join.json's inputs are the same now and its three files are on disk with its MD5), else why"""
    from .build import md5 as md5_or_none
    F = os.path.join(paths.BUILD, episode, "final"); jp = os.path.join(F, "join.json")
    if not os.path.exists(jp): return f"not joined (no {os.path.relpath(jp, paths.ROOT)})"
    J = json.load(open(jp))
    if "inputs" not in J: return "join.json has no record of its inputs (joined before 9.12.2026)"
    now = input_record(episode); ch = [k for k in sorted(set(now) | set(J["inputs"])) if now.get(k) != J["inputs"].get(k)]
    if ch: return "inputs changed: " + ", ".join(ch[:6]) + (" ..." if len(ch) > 6 else "")
    bad = [f for f, h in outputs(J).items() if md5_or_none(os.path.join(F, f)) != h]
    return "output missing or changed: " + ", ".join(bad) if bad else None

def join(episode):
    E = json.load(open(os.path.join(paths.EPISODES, episode, "episode.json"))); FPS = int(os.environ.get("FPS", "60")); OUT = E["out"]
    F = os.path.join(paths.BUILD, episode, "final"); os.makedirs(F, exist_ok=True); t_start = time.time(); inputs = input_record(episode)
    lst, audio, info, expect, heads, t = [], [], [], [], [], 0.0
    for i, (name, d) in enumerate(E["join"]):
        pic = os.path.join(paths.build_dir(episode, d), "out", "pic.mp4"); rows = FR.packets(pic); n = len(rows); keys = [round(p * FPS) for p, k in rows if k]
        pk = FR.packet_md5(pic)                                                       # decode order
        if i == 0: lst.append((pic, None, n)); expect += pk
        else:
            k2 = keys[1]; assert keys[0] == 0 and 60 <= k2 <= 250, keys[:3]
            head = os.path.join(F, f"{d}_head.mp4")
            run("ffmpeg", "-v", "error", "-y", "-i", pic, "-f", "lavfi", "-i", f"color=c={CREAM}:s=1920x1080:r={FPS},format=rgba,colorchannelmixer=aa={150 / 255:.4f},fade=t=out:st=0:d=0.12:alpha=1",
                "-filter_complex", "[0:v][1:v]overlay=enable='lt(t,0.15)'[v]", "-map", "[v]", "-frames:v", str(k2), "-c:v", "libx264", *_threads(), "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), head)
            assert len(FR.packets(head)) == k2, (d, k2)
            dec = decode_order(pic); j = [q for q, (p, k) in enumerate(dec) if k and round(p * FPS) == k2][0]
            assert sorted(round(p * FPS) for p, _ in dec[j:]) == list(range(k2, n)), (d, "the packets after the second keyframe are not exactly frames k2..n-1")
            hp = FR.packet_md5(head); heads.append((head, round(t * FPS), k2))
            lst += [(head, None, k2), (pic, k2, n - k2)]; expect += [None] + hp[1:] + pk[j:]
        a, sr = sf.read(os.path.join(paths.build_dir(episode, d), "out", "mix.wav")); assert sr == 48000 and len(a) >= n * 800 - 2400, (d, len(a), n * 800)   # the cold open's sound is 3 frames shorter than its picture
        a = a[:n * 800]; a = np.concatenate([a, np.zeros((n * 800 - len(a), a.shape[1]))]) if len(a) < n * 800 else a
        k = int(0.004 * sr); a[:k] *= np.linspace(0, 1, k)[:, None]; a[-k:] *= np.linspace(1, 0, k)[:, None]                   # 4 ms in and out: no click at a join
        audio.append(a); info.append({"part": name, "folder": d, "start": round(t, 3), "frames": n, "seconds": round(n / FPS, 3), "pic": md5(pic)}); t += n / FPS
    open(os.path.join(F, "list.txt"), "w").write("".join(f"file '{p}'\n" + (f"inpoint {ip / FPS:.6f}\n" if ip else "") + f"duration {m / FPS:.6f}\n" for p, ip, m in lst))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(F, "list.txt"), "-c", "copy", os.path.join(F, "pic_all.mp4"))
    sf.write(os.path.join(F, "mix_all.wav"), np.concatenate(audio), 48000)
    film = os.path.join(F, f"{OUT}.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(F, "pic_all.mp4"), "-i", os.path.join(F, "mix_all.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", film)
    tot = sum(p["frames"] for p in info)
    k, mx, end = FR.check(film, FPS, tot)                                             # number of frames, even frame times, the last frame in place
    got = FR.packet_md5(film); assert len(got) == len(expect), (len(got), len(expect))
    bad = [q for q, (x, y) in enumerate(zip(got, expect)) if y is not None and x != y]; assert not bad, ("packets differ from the parts", len(bad), bad[:5])
    nh = sum(m for _, _, m in heads); same = 0
    for head, s0, m in heads:
        a, b = FR.frame_md5(head), FR.frame_md5_at(film, s0, m, FPS); assert a == b, ("a head does not decode the same in the film", head, sum(x != y for x, y in zip(a, b))); same += m
    rep = {"episode": episode, "film": f"{OUT}.mp4", "md5": md5(film), "pic_all": md5(os.path.join(F, "pic_all.mp4")), "mix_all": md5(os.path.join(F, "mix_all.wav")),
           "frames": tot, "seconds": round(tot / FPS, 3), "largest_step": round(mx, 4), "last_frame": round(end, 4),
           "copied_packets_same": f"{len(got) - nh}/{len(got) - nh}", "head_packets_same": f"{nh - len(heads)}/{nh} (+ {len(heads)} first packets with SPS+PPS in front)",
           "head_frames_decoded_same": f"{same}/{nh}", "parts": info,
           "at": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds_to_join": round(time.time() - t_start, 1), "inputs": inputs}
    json.dump(info, open(os.path.join(F, "parts.json"), "w"), indent=1); json.dump(rep, open(os.path.join(F, "join.json"), "w"), indent=1)
    for p in info: print(f"{int(p['start'] // 60)}:{p['start'] % 60:05.2f}  {p['seconds']:7.2f} s  {p['part']}")
    print("frames", tot, "=", round(tot / FPS, 2), "s =", f"{int(tot / FPS // 60)}:{tot / FPS % 60:04.1f}", "| largest step", round(mx, 4), "| copied packets the same:", rep["copied_packets_same"], "| head frames decoded the same:", rep["head_frames_decoded_same"])
    print(rep["md5"], film)
    return rep

if __name__ == "__main__": join(sys.argv[1])
