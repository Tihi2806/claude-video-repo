"""waltkit.env: which environment this is. A film's bytes depend on it (Phase 1 lesson: architecture, ffmpeg / x264 version, x264 threads,
number of picture parts), so every reference and build record names its environment.
  name()          "mac" (Linux VM of the desktop app: aarch64, ffmpeg 4.4.2) | "cloud" (x86_64, ffmpeg 6.1.1) | "other"
  x264_threads()  the x264 thread count written into every encoder command (Phase 2d). Mac: "6", what x264 chose by itself on the 4-core VM;
                  measured 8.12.2026: the same bytes on 1, 2, 3 and 4 cores. Elsewhere None: x264 chooses, as before (not measured there;
                  the cloud's approved files of 6.12.2026 were made that way)
  fingerprint()   arch, cores, os, ffmpeg, python and package versions (for build.json)"""
import functools, os, platform, subprocess, sys

ENVS = {"mac": ("aarch64", "4.4.2"), "cloud": ("x86_64", "6.1.1")}
THREADS = {"mac": "6"}

@functools.lru_cache(None)
def ffmpeg_version():
    try: return subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split("\n")[0].split()[2]
    except Exception: return "?"
@functools.lru_cache(None)
def name():
    for k, (arch, ff) in ENVS.items():
        if platform.machine() == arch and ffmpeg_version().startswith(ff): return k
    return "other"
def x264_threads(): return THREADS.get(name())
def fingerprint():
    def ver(m):
        for n in (m, m.replace("praat-", "")):
            try: return __import__("importlib.metadata", fromlist=["version"]).version(n)
            except Exception: pass
        try: return __import__(m.replace("praat-", "").replace("-python", "").replace("-", "_")).__version__
        except Exception: return None
    osr = ""
    if os.path.exists("/etc/os-release"): osr = dict(l.rstrip().split("=", 1) for l in open("/etc/os-release") if "=" in l).get("PRETTY_NAME", "").strip('"')
    return {"name": name(), "arch": platform.machine(), "cores": os.cpu_count(), "os": osr, "ffmpeg": ffmpeg_version(), "x264_threads": x264_threads() or "auto",
            "python": platform.python_version(), **{m: ver(m) for m in ("skia-python", "numpy", "kokoro-onnx", "onnxruntime", "soundfile", "praat-parselmouth", "pocketsphinx")}}

if __name__ == "__main__":
    import json; print(json.dumps(fingerprint(), indent=1))
