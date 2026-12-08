"""waltkit.build: one part, phase by phase, with the same commands in the same order as paycheck-join/build_part.sh (Phase 1d):
voice -> align -> events -> sound -> render (2 picture parts in parallel) -> concat -> mux. Outputs go to build/<episode>/<part>/.
A phase is skipped when its inputs have not changed since it last ran (.phases.json keeps the MD5 of its inputs and its time);
with WALT_BUDGET=<seconds> the build stops before a phase that would not fit and says what is next.
usage: python3 -m waltkit.build <episode>/<part> [phase ...] [--from <phase>] [--force]"""
import hashlib, json, os, subprocess, sys, time
from . import paths

PHASES = ["voice", "align", "events", "sound", "render", "concat", "mux"]
EST = {"voice": 40, "align": 6, "events": 5, "sound": 6, "concat": 3, "mux": 4}          # first-run guesses (s); render: 1.2 s per second of film

def md5(p):
    if not os.path.exists(p): return None
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def kit_files(): d = os.path.join(paths.ROOT, "waltkit"); return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".py"))

class Part:
    def __init__(self, ref):
        self.ep, self.name = ref.strip("/").split("/"); self.src = paths.source_dir(self.ep, self.name); self.out = paths.build_dir(self.ep, self.name)
        self.cfg = json.load(open(os.path.join(self.src, "part.json"))); os.makedirs(os.path.join(self.out, "out"), exist_ok=True)
        self.module = f"episodes.{self.ep}.{self.name}.scenes"
        self.env = dict(os.environ, PYTHONPATH=paths.ROOT, FPS=os.environ.get("FPS", "60"), HANDS=os.environ.get("HANDS", "mitt"))
        self.stamp = os.path.join(self.out, ".phases.json")
        self.done = json.load(open(self.stamp)) if os.path.exists(self.stamp) else {}

    def scene_inputs(self):
        """what the picture and the events depend on: the part's code, the episode's shared code, the kit, the word times (+ chapter 1's, if imported)"""
        ep = os.path.join(paths.EPISODES, self.ep); fs = [os.path.join(self.src, f) for f in sorted(os.listdir(self.src)) if f.endswith((".py", ".json"))]
        fs += [os.path.join(ep, f) for f in sorted(os.listdir(ep)) if f.endswith(".py")] + kit_files() + [os.path.join(self.out, "cues.json")]
        for dep in self.cfg.get("after", []):
            d = paths.source_dir(self.ep, dep)
            if os.path.isdir(d): fs += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith((".py", ".json"))] + [os.path.join(paths.build_dir(self.ep, dep), "cues.json")]
        return fs
    def inputs(self, ph):
        o, s, k = self.out, self.src, os.path.join(paths.ROOT, "waltkit")
        if ph == "voice": return [os.path.join(s, "script.json"), os.path.join(k, "voice.py"), os.path.join(paths.MODELS, "voices-v1.0.bin")]
        if ph == "align": return [os.path.join(s, "part.json"), os.path.join(k, "align.py"), os.path.join(o, "voice.wav"), os.path.join(o, "cues.est.json")]
        if ph in ("events", "render"): return self.scene_inputs()
        if ph == "sound": return [os.path.join(o, "voice.wav"), os.path.join(o, "events.json"), os.path.join(k, "sound.py")]
        if ph == "concat": return [os.path.join(o, "out", "c0.mp4"), os.path.join(o, "out", "c1.mp4")]
        if ph == "mux": return [os.path.join(o, "out", "pic.mp4"), os.path.join(o, "out", "mix.wav")]
    def key(self, ph): return hashlib.md5(json.dumps([(os.path.relpath(f, paths.ROOT), md5(f)) for f in self.inputs(ph)]).encode()).hexdigest()

    def run(self, cmd, **kw): print("$", " ".join(cmd), flush=True); subprocess.run(cmd, cwd=self.out, env=self.env, check=True, **kw)
    def py(self, *a): return [sys.executable] + list(a)

    def phase(self, ph):
        if ph == "voice": self.run(self.py("-m", "waltkit.voice", os.path.join(self.src, "script.json"), self.out))
        elif ph == "align":
            if self.cfg.get("align") is None: print("align: none for this part (word times stay estimates)")
            else: self.run(self.py("-m", "waltkit.align", os.path.join(self.src, "part.json"), "cues.json", "voice.wav"))
        elif ph == "events": self.run(self.py("-m", self.module, "events"))
        elif ph == "sound": self.run(self.py("-m", "waltkit.sound"))
        elif ph == "render":
            t0 = time.time(); ps = [subprocess.Popen(self.py("-m", self.module, "chunk", str(i), "2", f"out/c{i}.mp4"), cwd=self.out, env=self.env) for i in range(2)]
            assert all(p.wait() == 0 for p in ps), "a picture part failed"; print("render seconds", round(time.time() - t0, 1))
        elif ph == "concat":
            open(os.path.join(self.out, "out", "list.txt"), "w").write("file 'c0.mp4'\nfile 'c1.mp4'\n")
            self.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "out/list.txt", "-c", "copy", "out/pic.mp4"])
        elif ph == "mux":
            name = self.cfg["out"]
            self.run(["ffmpeg", "-v", "error", "-y", "-i", "out/pic.mp4", "-i", "out/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                      "-shortest", "-movflags", "+faststart", f"out/{name}.mp4"])
            print(md5(os.path.join(self.out, "out", name + ".mp4")), f"out/{name}.mp4")
            subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"out/{name}.mp4"], cwd=self.out)

    def estimate(self, ph):
        if ph in self.done and "seconds" in self.done[ph]: return self.done[ph]["seconds"]
        if ph == "render":
            try: return 1.2 * json.load(open(os.path.join(self.out, "cues.json")))["duration"]
            except Exception: return 120
        return EST[ph]

    def build(self, phases, force=False):
        budget = float(os.environ.get("WALT_BUDGET", "0")); t_start = time.time()
        for ph in phases:
            if not force and ph in self.done and self.done[ph].get("key") == self.key(ph): print(f"[{ph}] unchanged, skipped"); continue
            if budget and time.time() - t_start + self.estimate(ph) > budget:
                print(f"STOP before [{ph}] (budget {budget:.0f} s, ~{self.estimate(ph):.0f} s needed). Next: walt build {self.ep}/{self.name} --from {ph}"); return False
            if ph == "voice": self.done.pop("align", None)
            print(f"[{ph}]", flush=True); t0 = time.time(); self.phase(ph)
            self.done[ph] = {"key": self.key(ph), "seconds": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}
            json.dump(self.done, open(self.stamp, "w"), indent=1); print(f"[{ph}] {self.done[ph]['seconds']} s", flush=True)
        return True

if __name__ == "__main__":
    a = sys.argv[1:]; ref = a.pop(0); force = "--force" in a; a = [x for x in a if x != "--force"]
    if "--from" in a: i = a.index("--from"); ph = PHASES[PHASES.index(a[i + 1]):]
    else: ph = a or PHASES
    sys.exit(0 if Part(ref).build(ph, force) else 3)
