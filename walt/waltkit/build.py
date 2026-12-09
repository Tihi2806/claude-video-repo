"""waltkit.build: one part, phase by phase, with the same commands in the same order as paycheck-join/build_part.sh (Phase 1d):
voice -> align -> events -> sound -> render -> concat -> mux. Outputs go to build/<episode>/<part>/.
build.json (Phase 2e; was .phases.json) keeps, per phase: every input (files with MD5, environment variables, the environment from waltkit.env),
every output with its MD5, the time it took. A phase is skipped only when its inputs are the same AND every output is still there with the
recorded MD5. walt build <part> --dry says what would run and why. Approvals (walt approve) are added to build.json and the episode's reference.
Word times (Phase 2e): voice writes the estimates once (cues.est.json); align always starts from them and writes cues.json, so a build that
goes on gives the same cues.json as a build from zero.
with WALT_BUDGET=<seconds> the build stops before a phase that would not fit and says what is next.
Picture parts (Phase 2c): an episode can fix their number (episode.json "pieces"; paycheck: 2, its approved reference); otherwise a part gets
ceil(frames / 2400), at least 2. Render: all picture parts at once, two at a time (one process each, draws and encodes), or, when WALT_BUDGET is
set and that would not fit, in steps: frames drawn by 4 workers into zstd files in WALT_TMP (default /tmp/walt-<user>: every chat is another
user of the VM and /tmp outlives the chat, so a folder made by another chat cannot be written; Phase 3), each step inside the budget,
then one x264 run per picture part with the same command (same bytes). A picture part is one x264 run: if that run cannot fit in the budget,
the build says so and stops before drawing anything; bytes are not changed to make it fit.
usage: python3 -m waltkit.build <episode>/<part> [phase ...] [--from <phase>] [--force] [--dry]"""
import ast, hashlib, json, math, os, re, shutil, subprocess, sys, time
from . import paths

PHASES = ["voice", "align", "events", "sound", "render", "concat", "mux"]
EST = {"voice": 40, "align": 6, "events": 5, "sound": 6, "concat": 3, "mux": 4}          # first-run guesses (s); render: 1.2 s per second of film
MAX_PIECE = 2400                       # frames of a picture part, new episodes (Phase 2c, CEO 8.12.2026): one x264 run of ~40 s on the Mac VM
SEG = 60                               # frames per drawing step (render in steps)
ENC_FPS, DRAW_S = 55.0, 0.15           # first-run guesses: x264 frames per second (Mac VM: ~60), seconds per frame per drawing worker
MARGIN = 8                             # seconds kept free in a budget
def _user():
    try: import pwd; return pwd.getpwuid(os.getuid()).pw_name
    except Exception: return str(os.getuid())
TMP = os.environ.get("WALT_TMP") or f"/tmp/walt-{_user()}"                  # one per chat (Phase 3, error 1 of the Phase 2 review)

def md5(p):
    if not os.path.exists(p): return None
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def frames(p):
    """number of video packets (= frames) in a file"""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True, check=True)
    return int(r.stdout.strip())
TOOLING = {"build.py", "join.py", "verify.py", "voice.py", "align.py", "sound.py"}    # kit modules that do not draw: not inputs of events / render
def kit_files(scene=False):
    d = os.path.join(paths.ROOT, "waltkit"); return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".py") and not (scene and f in TOOLING))
def font_files(): return sorted(os.path.join(paths.FONTS, f) for f in os.listdir(paths.FONTS))

ENV_VARS = ("FPS", "HANDS", "FONTS", "CUES", "SCRIPT")                               # read by the kit or the scenes (finding 4 of the Phase 1 review)
# Phase 3 (error 2 of the Phase 2 review): the variables a part's own code reads (Short #1: TITLE, HOOK_TAG) are found in its code and recorded
# with the ones above; a read the scan cannot name stops the build unless part.json "env" names the variables. Unset = null, the same as a
# record made before Phase 3 (why() compares with .get), so records of unset variables stay valid.
ENV_READ = re.compile(r"""(?:environ\.get|environ\.setdefault|getenv)\(\s*["']([A-Za-z_][A-Za-z0-9_]*)["']|environ\[\s*["']([A-Za-z_][A-Za-z0-9_]*)["']\s*\]""")
ENV_ANY = re.compile(r"\benviron\b|\bgetenv\b")

def _module_file(dotted):
    """waltkit.a.b -> its file (package -> __init__.py), None outside waltkit or when it does not exist"""
    if dotted != "waltkit" and not dotted.startswith("waltkit."): return None
    p = os.path.join(paths.ROOT, *dotted.split("."))
    if os.path.isfile(os.path.join(p, "__init__.py")): return os.path.join(p, "__init__.py")
    return p + ".py" if os.path.isfile(p + ".py") else None
def _imported(f):
    """dotted names a file imports (relative imports resolved), with each name of a from-import as a possible submodule"""
    rel = os.path.relpath(f, paths.ROOT)[:-3].split(os.sep); pkg = rel[:-1] if rel[-1] != "__init__" else rel[:-1]
    out = []
    for n in ast.walk(ast.parse(open(f).read())):
        if isinstance(n, ast.Import): out += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            base = ".".join(pkg[:len(pkg) - n.level + 1]) if n.level else ""
            mod = ".".join(x for x in (base, n.module or "") if x); out += [mod] + [f"{mod}.{a.name}" for a in n.names if a.name != "*"]
    return out
def kit_deps(files):
    """kit files in subpackages (waltkit/<pkg>/...) that the given code reaches through imports, with each package's __init__.py.
    Top-level kit files are inputs of every part anyway (kit_files); tools (TOOLING) are not followed. Paycheck reaches none (Phase 3)."""
    seen, todo, deps = set(), list(files), set()
    while todo:
        f = todo.pop()
        if f in seen or not f.endswith(".py"): continue
        seen.add(f)
        for name in _imported(f):
            p = _module_file(name)
            if not p: continue
            r = os.path.relpath(p, os.path.join(paths.ROOT, "waltkit")).split(os.sep)
            if len(r) == 1 and r[0] in TOOLING: continue
            if len(r) > 1:
                deps.add(p); init = os.path.join(paths.ROOT, "waltkit", r[0], "__init__.py")
                if os.path.isfile(init): deps.add(init)
            todo.append(p)
    return sorted(deps)
ENV_OF = {"voice": ("name", "kokoro-onnx", "onnxruntime", "numpy", "praat-parselmouth", "soundfile"), "align": ("name", "ffmpeg", "pocketsphinx"),
          "events": ("name",), "sound": ("name", "ffmpeg", "numpy", "soundfile"), "render": ("name", "ffmpeg", "x264_threads", "skia-python", "numpy"),
          "concat": ("name", "ffmpeg"), "mux": ("name", "ffmpeg")}
FACT_FILES = ("figures.py", "sources.json")                                          # Phase 3a fix 3: remembered by what they put on screen (Part.facts)
def _facts_diff(a, b):
    """names of the figures and sources whose screen record differs between two facts records"""
    a, b = a or {}, b or {}
    return [n for k in ("figures", "sources") for x, y in [(a.get(k, {}), b.get(k, {}))] for n in sorted(set(x) | set(y)) if x.get(n) != y.get(n)] or ["record"]

class Part:
    def __init__(self, ref):
        self.ep, self.name = ref.strip("/").split("/"); self.src = paths.source_dir(self.ep, self.name); self.out = paths.build_dir(self.ep, self.name)
        self.cfg = json.load(open(os.path.join(self.src, "part.json"))); os.makedirs(os.path.join(self.out, "out"), exist_ok=True)
        ep = os.path.join(paths.EPISODES, self.ep, "episode.json"); self.ep_cfg = json.load(open(ep)) if os.path.exists(ep) else {}
        self.module = f"episodes.{self.ep}.{self.name}.scenes"
        self.env = dict(os.environ, PYTHONPATH=paths.ROOT, FPS=os.environ.get("FPS", "60"), HANDS=os.environ.get("HANDS", "mitt"))
        self.stamp = os.path.join(self.out, "build.json")
        self.rec = json.load(open(self.stamp)) if os.path.exists(self.stamp) else {"part": f"{self.ep}/{self.name}", "phases": {}}
        self.done = self.rec["phases"]; self._fp = None

    def fingerprint(self):
        if self._fp is None:
            from .env import fingerprint; self._fp = fingerprint()
            if self._fp["x264_threads"] == "auto": self._fp["x264_threads"] = f"auto ({self._fp['cores']} cores)"     # x264 then depends on the cores
        return self._fp
    def save(self): json.dump(self.rec, open(self.stamp, "w"), indent=1)

    def scene_inputs(self):
        """what the picture and the events depend on: the part's code, the episode's shared code and episode.json, the kit, the fonts,
        the word times (+ chapter 1's code and word times, if imported)"""
        ep = os.path.join(paths.EPISODES, self.ep); fs = [os.path.join(self.src, f) for f in sorted(os.listdir(self.src)) if f.endswith((".py", ".json"))]
        skip = FACT_FILES if self.facts() is not None else ()                         # Phase 3a fix 3: figures.py, sources.json -> input_record "facts"
        fs += [os.path.join(ep, f) for f in sorted(os.listdir(ep)) if f.endswith((".py", ".json")) and f not in skip] + kit_files(scene=True) + font_files() + [os.path.join(self.out, "cues.json")]
        for dep in self.cfg.get("after", []):
            d = paths.source_dir(self.ep, dep)
            if os.path.isdir(d): fs += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith((".py", ".json"))] + [os.path.join(paths.build_dir(self.ep, dep), "cues.json")]
        return fs + kit_deps(self.code_files(own=True))                                    # Phase 3: waltkit subpackages the part imports
    def code_files(self, own=False):
        """the Python the part runs that is not the top-level kit: its folder, the episode's folder, the parts it comes after (+ kit subpackages)"""
        ep = os.path.join(paths.EPISODES, self.ep); dirs = [self.src, ep] + [paths.source_dir(self.ep, d) for d in self.cfg.get("after", [])]
        fs = [os.path.join(d, f) for d in dirs if os.path.isdir(d) for f in sorted(os.listdir(d)) if f.endswith(".py")]
        return fs if own else fs + kit_deps(fs)
    def facts(self):
        """Phase 3a fix 3: for an episode with figures.py, what its figures and sources can put on screen (waltkit.facts.report.screen: values,
        formats, expressions, round figures said, chip and receipt names) is an input of events and render in place of the MD5 of figures.py
        and sources.json, so a new opened or expires date (the scheduled number check) asks for no render. None for an episode without
        figures.py: paycheck's inputs and records stay as they were."""
        if not hasattr(self, "_facts"):
            self._facts = None; ep = os.path.join(paths.EPISODES, self.ep)
            if os.path.isfile(os.path.join(ep, "figures.py")):
                self.figures_reads()
                from .facts.report import load, screen
                try: self._facts = screen(load(ep))
                except Exception as e: raise SystemExit(f"STOP: episodes/{self.ep}/figures.py: {type(e).__name__}: {e}. Nothing changed.")
        return self._facts
    def figures_reads(self):
        """the build remembers F of figures.py, not the file (fix 3), so the part's code may take only F from it; anything else stops the build"""
        ep = os.path.join(paths.EPISODES, self.ep); mod = f"episodes.{self.ep}.figures"; bad = []
        for f in self.code_files(own=True):
            if os.path.realpath(f) == os.path.realpath(os.path.join(ep, "figures.py")): continue
            pkg = os.path.relpath(f, paths.ROOT)[:-3].split(os.sep)[:-1]
            for n in ast.walk(ast.parse(open(f).read())):
                if isinstance(n, ast.Import): took = [a.name for a in n.names if a.name == mod or a.name.startswith(mod + ".")]
                elif isinstance(n, ast.ImportFrom):
                    m = ".".join(x for x in (".".join(pkg[:len(pkg) - n.level + 1]) if n.level else "", n.module or "") if x)
                    took = [a.name for a in n.names if a.name != "F"] if m == mod else (["figures"] if m == f"episodes.{self.ep}" and any(a.name == "figures" for a in n.names) else [])
                else: continue
                if took: bad.append(f"{os.path.relpath(f, paths.ROOT)}:{n.lineno} ({', '.join(took)})")
        if bad: raise SystemExit(f"STOP: {'; '.join(bad)} takes more than F from episodes/{self.ep}/figures.py. The build remembers F (what its figures "
                                 f"and sources can put on screen), not the file, so a part reads figures only through F. Nothing changed.")
    def part_env(self):
        """environment variables the part's code reads, besides ENV_VARS (Phase 3); stops on a read it cannot name, unless part.json "env" names them"""
        if getattr(self, "_penv", None) is None:
            names, loose = set(self.cfg.get("env", [])), []
            for f in self.code_files():
                for i, line in enumerate(open(f), 1):
                    if line.lstrip().startswith("#") or not ENV_ANY.search(line): continue
                    found = [a or b for a, b in ENV_READ.findall(line)]
                    if found: names.update(found)
                    else: loose.append(f"{os.path.relpath(f, paths.ROOT)}:{i}")
            if loose and "env" not in self.cfg:
                raise SystemExit(f"STOP: {', '.join(loose)} reads the environment without a name the build can record; list the variables in part.json \"env\". Nothing changed.")
            self._penv = sorted(names - set(ENV_VARS))
        return self._penv
    def inputs(self, ph):
        o, s, k = self.out, self.src, os.path.join(paths.ROOT, "waltkit")
        if ph == "voice": return [os.path.join(s, "script.json"), os.path.join(k, "voice.py"), os.path.join(paths.MODELS, "kokoro-v1.0.onnx"), os.path.join(paths.MODELS, "voices-v1.0.bin")]
        if ph == "align": return [os.path.join(s, "part.json"), os.path.join(k, "align.py"), os.path.join(o, "voice.wav"), os.path.join(o, "cues.est.json")]
        if ph in ("events", "render"): return self.scene_inputs()
        if ph == "sound": return [os.path.join(o, "voice.wav"), os.path.join(o, "events.json"), os.path.join(k, "sound.py")]
        if ph == "concat": return [os.path.join(o, "out", c) for c in self.piece_files()]
        if ph == "mux": return [os.path.join(s, "part.json"), os.path.join(o, "out", "pic.mp4"), os.path.join(o, "out", "mix.wav")]
    def outputs(self, ph):
        return {"voice": ["voice.wav", "cues.est.json"], "align": ["cues.json"], "events": ["events.json"], "sound": ["out/mix.wav"],
                "render": [f"out/{c}" for c in self.piece_files()], "concat": ["out/pic.mp4"], "mux": [f"out/{self.cfg['out']}.mp4"]}[ph]
    def input_record(self, ph):
        fp = self.fingerprint(); r = {os.path.relpath(f, paths.ROOT): md5(f) for f in self.inputs(ph)}
        if ph in ("events", "render"): r.update({f"env:{v}": os.environ.get(v, self.env.get(v)) for v in list(ENV_VARS) + self.part_env()})
        if ph in ("events", "render") and self.facts() is not None: r["facts"] = self.facts()      # Phase 3a fix 3
        if ph == "render": r["pieces"] = self.pieces()
        r.update({f"env.{e}": fp.get(e) for e in ENV_OF[ph]}); return r
    def key(self, ph): return hashlib.md5(json.dumps(sorted(self.input_record(ph).items())).encode()).hexdigest()
    def why(self, ph):
        """None when the phase can be skipped, else the reason it runs"""
        d = self.done.get(ph)
        if not d or "inputs" not in d: return "no record"
        now = self.input_record(ph); ch = [k for k in sorted(set(now) | set(d["inputs"])) if now.get(k) != d["inputs"].get(k)]
        ch = [k if k != "facts" else f"facts ({', '.join(_facts_diff(now.get(k), d['inputs'].get(k))[:6])})" for k in ch]
        if ch: return "inputs changed: " + ", ".join(ch[:6]) + (" ..." if len(ch) > 6 else "")
        bad = [f for f, h in d.get("outputs", {}).items() if md5(os.path.join(self.out, f)) != h]
        if bad: return "output missing or changed: " + ", ".join(bad)
        return None
    def record(self, ph, seconds):
        self.done[ph] = {"inputs": self.input_record(ph), "outputs": {f: md5(os.path.join(self.out, f)) for f in self.outputs(ph)},
                         "seconds": round(seconds, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.rec["env"] = self.fingerprint(); self.rec["kit"] = hashlib.md5("".join(md5(f) for f in kit_files()).encode()).hexdigest(); self.save()

    # ---------------------------------------------------------------- picture parts (Phase 2c)
    def nframes(self):
        k = self.key("events")
        if self.rec.get("frames", {}).get("key") != k:
            r = subprocess.run(self.py("-m", self.module, "n"), cwd=self.out, env=self.env, capture_output=True, text=True, check=True)
            self.rec["frames"] = {"key": k, "n": int(r.stdout.split()[-1])}
        return self.rec["frames"]["n"]
    def pieces(self):
        p = self.ep_cfg.get("pieces"); return p if p else max(2, math.ceil(self.nframes() / MAX_PIECE))
    def ranges(self):
        N, n = self.nframes(), self.pieces(); return [(N * i // n, N * (i + 1) // n) for i in range(n)]
    def piece_files(self): return [f"c{i}.mp4" for i in range(self.pieces())]
    def rate(self, name, default):
        return self.rec.get("rates", {}).get(name, default)
    def set_rate(self, name, v): self.rec.setdefault("rates", {})[name] = round(v, 4)

    def steps_started(self):
        """a render in steps of the same inputs is under way (picture parts encoded or frames drawn): it goes on in steps"""
        st = self.rec.get("render.steps", {}); tmp = os.path.join(TMP, self.ep, self.name, self.key("render")[:12])
        return st.get("key") == self.key("render") and (any(st.get("encoded", {}).values()) or (os.path.isdir(tmp) and any(f.endswith(".zst") for f in os.listdir(tmp))))

    def render_direct(self):
        n = self.pieces(); t0 = time.time()
        for g in range(0, n, 2):                                                    # two picture parts at a time, as paycheck's 2
            ps = [subprocess.Popen(self.py("-m", self.module, "chunk", str(i), str(n), f"out/c{i}.mp4"), cwd=self.out, env=self.env) for i in range(g, min(n, g + 2))]
            assert all(p.wait() == 0 for p in ps), "a picture part failed"
        shutil.rmtree(os.path.join(TMP, self.ep, self.name), ignore_errors=True); self.rec.pop("render.steps", None)   # frames of an older render in steps
        print("render seconds", round(time.time() - t0, 1)); return True

    def render_steps(self, budget, t_start):
        """draw in steps into WALT_TMP, encode each picture part in one run; returns True when every picture part is encoded"""
        rng = self.ranges(); n = len(rng); left = lambda: budget - (time.time() - t_start) - MARGIN
        enc = self.rate("enc_fps", ENC_FPS); need = max(b - a for a, b in rng) / enc
        if need > budget - MARGIN:
            print(f"STOP: a picture part of {max(b - a for a, b in rng)} frames is one x264 run of ~{need:.0f} s; this command may take {budget:.0f} s. "
                  f"Nothing drawn, nothing changed. Run it where the measured command limit is at least {need + MARGIN + 5:.0f} s"
                  + ("" if self.ep_cfg.get("pieces") else f" (or lower MAX_PIECE)") + "."); return None
        tmp = os.path.join(TMP, self.ep, self.name, self.key("render")[:12])
        try: os.makedirs(tmp, exist_ok=True); open(os.path.join(tmp, ".w"), "w").close()
        except OSError as e: print(f"STOP: cannot write {tmp} ({e.strerror}); it was made by another chat. Set WALT_TMP=<a new folder>. Nothing changed."); return None
        st = self.rec.get("render.steps", {}); st = st if st.get("key") == self.key("render") else {"key": self.key("render"), "encoded": {}}
        self.rec["render.steps"] = st
        for i, (a, b) in enumerate(rng):
            out = os.path.join(self.out, "out", f"c{i}.mp4")
            if st["encoded"].get(f"c{i}.mp4") and st["encoded"][f"c{i}.mp4"] == md5(out): print(f"c{i}: encoded earlier"); continue
            segs = [(x, min(x + SEG, b)) for x in range(a, b, SEG)]; fn = lambda x, y: os.path.join(tmp, f"c{i}-{x:06d}-{y:06d}.zst")
            todo = [sg for sg in segs if not os.path.exists(fn(*sg))]; run_ = []; drawn = 0
            free, need_b = __import__("shutil").disk_usage(tmp).free, sum(y - x for x, y in todo) * 450_000     # zstd -1 frames: 170-330 KB (Phase 1)
            if free < need_b: print(f"STOP: c{i} needs ~{need_b / 1e9:.1f} GB in {tmp}, {free / 1e9:.1f} GB free. Nothing changed."); return None
            while todo or run_:
                per = self.rate("draw_s", DRAW_S) * SEG
                while todo and len(run_) < 4 and left() > per:
                    x, y = todo.pop(0); cmd = f"{sys.executable} -m {self.module} raw {x} {y} | zstd -1 -q -f -o {fn(x, y)}.part && mv {fn(x, y)}.part {fn(x, y)}"
                    run_.append((subprocess.Popen(["bash", "-c", "set -o pipefail; " + cmd], cwd=self.out, env=self.env), time.time(), y - x))
                if not run_: break
                time.sleep(0.2)
                for r in [r for r in run_ if r[0].poll() is not None]:
                    assert r[0].returncode == 0, "a drawing step failed"; run_.remove(r); drawn += r[2]; self.set_rate("draw_s", (time.time() - r[1]) / r[2])
            missing = sum(1 for sg in segs if not os.path.exists(fn(*sg)))
            print(f"c{i}: {drawn} frames drawn now, {len(segs) - missing}/{len(segs)} steps on disk ({tmp})", flush=True)
            if missing: return False
            if left() < (b - a) / enc: print(f"c{i}: encoding needs ~{(b - a) / enc:.0f} s, {max(0, left()):.0f} s left in this command"); return False
            t0 = time.time(); files = " ".join(fn(*sg) for sg in segs)
            subprocess.run(["bash", "-c", f"set -o pipefail; zstd -dcq {files} | {sys.executable} -m {self.module} enc {i} {n} out/c{i}.mp4"], cwd=self.out, env=self.env, check=True)
            assert frames(out) == b - a, (out, frames(out), b - a)
            self.set_rate("enc_fps", (b - a) / (time.time() - t0)); st["encoded"][f"c{i}.mp4"] = md5(out)
            for sg in segs:                                                         # the drawn frames are not needed any more (WALT_TMP, outside the connected folder)
                try: os.remove(fn(*sg))
                except OSError: pass
            print(f"c{i}: encoded {b - a} frames in {time.time() - t0:.1f} s"); self.save()
        return True

    def run(self, cmd, **kw): print("$", " ".join(cmd), flush=True); subprocess.run(cmd, cwd=self.out, env=self.env, check=True, **kw)
    def py(self, *a): return [sys.executable] + list(a)

    def phase(self, ph):
        if ph == "voice":
            self.run(self.py("-m", "waltkit.voice", os.path.join(self.src, "script.json"), self.out))
            shutil.copyfile(os.path.join(self.out, "cues.json"), os.path.join(self.out, "cues.est.json"))    # the estimates, kept as they came out of the voice
        elif ph == "align":                                                         # always from the estimates (finding 5 of the Phase 1 review)
            if self.cfg.get("align") is None:
                shutil.copyfile(os.path.join(self.out, "cues.est.json"), os.path.join(self.out, "cues.json")); print("align: none for this part (word times stay estimates)")
            else: self.run(self.py("-m", "waltkit.align", os.path.join(self.src, "part.json"), "cues.est.json", "cues.json", "voice.wav"))
        elif ph == "events": self.run(self.py("-m", self.module, "events"))
        elif ph == "sound": self.run(self.py("-m", "waltkit.sound"))
        elif ph == "render": return self.render_direct()
        elif ph == "concat":                                                     # Phase 2a: a "duration" line per file (ffmpeg 4.4.2 rounds a file's length to 1 ms otherwise)
            fps = int(self.env["FPS"]); cs = self.piece_files()
            open(os.path.join(self.out, "out", "list.txt"), "w").write("".join(f"file '{c}'\nduration {frames(os.path.join(self.out, 'out', c)) / fps:.6f}\n" for c in cs))
            self.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "out/list.txt", "-c", "copy", "out/pic.mp4"])
            from .checks import frames as _fr
            k, mx, end = _fr.check(os.path.join(self.out, "out", "pic.mp4"), fps, sum(frames(os.path.join(self.out, "out", c)) for c in cs))
            print(f"pic.mp4: {k} frames, largest step {mx:.4f} frame")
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

    def build(self, phases, force=False, dry=False):
        budget = float(os.environ.get("WALT_BUDGET", "0")); t_start = time.time()
        for ph in phases:
            w = "forced" if force else self.why(ph)
            if dry: print(f"[{ph}] " + (f"would run: {w}" if w else "unchanged")); continue
            if not w: print(f"[{ph}] unchanged, skipped"); continue
            if budget and ph != "render" and time.time() - t_start + self.estimate(ph) > budget:
                print(f"STOP before [{ph}] (budget {budget:.0f} s, ~{self.estimate(ph):.0f} s needed). Next: walt build {self.ep}/{self.name} --from {ph}"); return False
            print(f"[{ph}] ({w})", flush=True); t0 = time.time()
            if ph == "render" and budget and (os.environ.get("WALT_RENDER") == "steps" or self.steps_started() or time.time() - t_start + self.estimate(ph) > budget - MARGIN):
                print(f"[render] in steps (budget {budget:.0f} s)", flush=True); ok = self.render_steps(budget, t_start); self.save()
                if not ok:
                    if ok is False: print(f"STOP in [render]: not finished in this command. Next: walt build {self.ep}/{self.name} --from render")
                    return False
            else: self.phase(ph)
            self.record(ph, time.time() - t0); print(f"[{ph}] {self.done[ph]['seconds']} s", flush=True)
        return True

if __name__ == "__main__":
    a = sys.argv[1:]; ref = a.pop(0); force, dry = "--force" in a, "--dry" in a; a = [x for x in a if x not in ("--force", "--dry")]
    if "--from" in a: i = a.index("--from"); ph = PHASES[PHASES.index(a[i + 1]):]
    else: ph = a or PHASES
    sys.exit(0 if Part(ref).build(ph, force, dry) else 3)
