"""waltkit.checks.frames: what a joined or concatenated file must keep (Phase 2).
  packets(f)          [(pts seconds, keyframe)] of the video stream, in time order
  spacing(f, fps)     (frames, largest step between two frames in frames, last frame time minus (frames - 1) / fps in frames)
  check(f, fps, n)    assert: n frames, every step 1 frame (+-0.01), the last frame where it belongs (+-0.12 frame)
  packet_md5(f)       MD5 of every video packet's data, in decode order (no decoding: copied packets must be the same bytes)
  frame_md5(f, a, b)  MD5 of decoded frames a..b-1 (all if no range)
  frame_md5_at(f, s, n)  MD5 of decoded frames s..s+n-1, by seeking
usage: python3 -m waltkit.checks.frames <file.mp4> [frames]"""
import subprocess, sys
import numpy as np

def _probe(f, entries):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entries, "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.split("\n")
def packets(f): return sorted((float(l.split(",")[0]), "K" in l.split(",")[1]) for l in _probe(f, "packet=pts_time,flags") if l)
def spacing(f, fps=60):
    rows = packets(f); t = np.array([r[0] for r in rows]); step = np.diff(t) * fps
    return len(rows), float(step.max()) if len(step) else 1.0, float((t[-1] - (len(rows) - 1) / fps) * fps)
def check(f, fps=60, n=None):
    k, mx, end = spacing(f, fps)
    assert n is None or k == n, (f, "frames", k, n)
    assert abs(mx - 1) < 0.01 and abs(end) < 0.12, (f, "frame times are not evenly spaced", round(mx, 4), round(end, 4))
    return k, mx, end
def _md5_lines(cmd): return [l.split(",")[-1].strip() for l in subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split("\n") if l and not l.startswith("#")]
def packet_md5(f): return _md5_lines(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v", "-c", "copy", "-f", "framemd5", "-"])
def frame_md5(f, a=None, b=None):
    sel = [] if a is None else ["-vf", f"select='between(n\\,{a}\\,{b - 1})'", "-vsync", "0"]
    return _md5_lines(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v"] + sel + ["-f", "framemd5", "-"])

def frame_md5_at(f, start, n, fps=60):
    """MD5 of decoded frames start..start+n-1 (seeks: the first frame at or after start / fps - 0.004 s)"""
    return _md5_lines(["ffmpeg", "-v", "error", "-ss", f"{start / fps - 0.004:.6f}", "-i", f, "-map", "0:v", "-frames:v", str(n), "-f", "framemd5", "-"])

if __name__ == "__main__":
    f = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else None; k, mx, end = check(f, 60, n)
    print(f"{f}: {k} frames, largest step {mx:.4f} frame, last frame {end:+.4f} frame: ok")
