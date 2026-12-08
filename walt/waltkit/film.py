"""waltkit.film: what every part repeated (Phase 1c). Loading the script and the word times, WT / CS / CE, phrase subtitles, source chips,
render (cut flash, slow zoom), the 3-sample blur and the command line. The newest variant of each piece; the older behaviour is a parameter of
the part. Two layouts: "long" (16:9, chapters and cold open) and "short" (9:16, Short #1).

Taken from (the bodies are the same text; a global X became self.X):
  chips, _chunks, subtitle, render, frame   chapters 3-8 (chips: chapter 8, with *side; render: with ZOOM, from chapter 3 on)
  _chunks_words                             the cold open (subtitles from the spoken words, no `show`)
  wrap, chips_short, subtitle_short, render_short, frame_short     Short #1
  the command line                          chapter 8 (n, cuts, events, test, full, chunk) + the Short's seg; raw and enc (render in steps)
Parameters of a part: tail (seconds of the voice file cut from the end: 1.2 for the chapters, None for the cold open and the Short),
lead and strip (WT: the cold open used lead 0.08 and no ":"), subs ("show" or "words"), span (the cold open's scenes take t0, t1).
In a part:  film = Film(__file__); WT, CS, CE, DUR = film.timing() ... film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS) ...
            if __name__ == "__main__": film.cli(events)"""
import json, math, os, subprocess, sys
import numpy as np
from .anim import *
from . import paths as _paths

def _norm(s): return s.lower().strip(".,?!:").replace("'s", "")
def threads():
    """["-threads", N] where waltkit.env has the thread count for this environment (Mac: 6, Phase 2d), else nothing (x264 chooses)"""
    from .env import x264_threads; t = x264_threads(); return ["-threads", t] if t else []
def x264(w, h, fps, crf, out):
    """the one encoder command of a picture part (chunk, seg and enc use it): raw RGBA on stdin -> H.264 crf, veryfast, yuv420p"""
    return ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", *threads(), "-crf", crf, "-preset", "veryfast", "-pix_fmt", "yuv420p", out]

class Film:
    SUB = (-1 / 240, 0.0, 1 / 240)                                             # 180 deg shutter at 60 fps; samples never cross a cut
    VW, VH = 1080, 1920

    def __init__(self, path, layout="long", tail=1.2, lead=0.0, strip=".,?!:", subs="show", span=False):
        self.episode, self.part = _paths.part_of(path); self.layout, self.subs, self.span = layout, subs, span
        self.HERE = _paths.source_dir(self.episode, self.part); self.OUT = _paths.build_dir(self.episode, self.part)
        self.FPS = int(os.environ.get("FPS", "60")); cues, script = "cues.json", "script.json"
        if layout == "short": cues, script = os.environ.get("CUES", cues), os.environ.get("SCRIPT", script)   # as Short #1 (hook comparisons)
        self.D = json.load(open(os.path.join(self.OUT, cues))); self.CUES = {c["id"]: c for c in self.D["cues"]}
        self.DUR = self.D["duration"] - tail if tail else self.D["duration"]
        sc = json.load(open(os.path.join(self.HERE, script)))["cues"]
        self.SCRIPT = {c["id"]: c for c in sc}; self.SHOW = {c["id"]: c.get("show", c["text"]) for c in sc}
        self.lead, self.strip = lead, strip; self.CHIPS = []; self.CHUNKS = None
        if layout == "short": self.render, self.frame = self.render_short, self.frame_short

    def timing(self):
        CUES, strip, lead0 = self.CUES, self.strip, self.lead
        def WT(cue, word, n=0, lead=lead0):
            ws = [w for w in CUES[cue]["words"] if w["text"].lower().strip(strip).replace("'s", "") == word]; return ws[n]["start"] - lead
        def CS(cue): return CUES[cue]["start"]
        def CE(cue): return CUES[cue]["end"]
        self.WT, self.CS, self.CE = WT, CS, CE
        return WT, CS, CE, self.DUR

    def scene_of(self, t): return max(i for i in range(len(self.CUT) - 1) if t >= self.CUT[i])

    def scenes(self, cut, scenes, zoom=None):
        """the cuts and one function per scene; zoom = (z, x, y) per scene (default 1.0 at (W / 2, 560), as the chapters before ZOOM)"""
        self.CUT = cut
        self.SCENES = scenes if not self.span else [(lambda c, t, s=s, k=k: s(c, t, cut[k], cut[k + 1])) for k, s in enumerate(scenes)]
        self.ZOOM = zoom if zoom is not None else [(1.0, W / 2, 560)] * len(scenes)
        if self.layout == "long": self.CHUNKS = self._chunks() if self.subs == "show" else self._chunks_words()
        return self

    def chips(self, chips):
        self.CHIPS = chips; return self

    def short(self, cam, title_card, end_plate, hook_tag=""):
        """Short #1: the camera, the title card and the end plate are the part's own (scene) code"""
        self.cam, self.title_card, self.end_plate, self.HOOK_TAG = cam, title_card, end_plate, hook_tag; return self

    # ------------------------------------------------------------------ long (16:9)
    def chip_layer(self, c, t):
        for a, b, txt, *side in self.CHIPS:
            if a <= t < b:
                k = ease(lin(t, a, a + 0.3)) * (1 - ease(lin(t, b - 0.2, b))); im = text(txt, 25, NAVY, 700); w = im.width() + 44; x1 = (W - 50 + 30 * (1 - k)) if not side else (50 + w - 30 * (1 - k))
                c.drawRRect(RR(x1 - w, 36, x1, 92, 28), F(WHITE, 240 * k)); c.drawRRect(RR(x1 - w, 36, x1, 92, 28), S(NAVY, 4, 255 * k)); put(c, im, x1 - 22, 64, a=k, anchor="r")

    def _chunks(self):
        """phrase subtitles from the `show` text (figures as digits; a digit token takes the time of the spoken words it stands for); a "|" in `show` forces a break there (as chapter 3)"""
        out = []
        for cu in self.D["cues"]:
            raw = self.SCRIPT[cu["id"]].get("show", cu["text"]).split(); forced = "|" in raw; show = [q for q in raw if q != "|"]; brk = set(); n_ = 0
            for q in raw:
                if q == "|": brk.add(n_ - 1)
                else: n_ += 1
            sp = cu["words"]; j = 0; toks = []
            for i, tk in enumerate(show):
                while j < len(sp) - 1 and _norm(sp[j]["text"]) != _norm(tk) and any(_norm(q["text"]) == _norm(tk) for q in sp[j:]): j += 1
                toks.append((tk, sp[min(j, len(sp) - 1)]["start"]))
                if _norm(sp[min(j, len(sp) - 1)]["text"]) == _norm(tk): j += 1
                else:
                    nxt = _norm(show[i + 1]) if i + 1 < len(show) else None
                    while j < len(sp) and _norm(sp[j]["text"]) != nxt: j += 1
            total = len(" ".join(tk for tk, _ in toks)); n = max(1, math.ceil(total / 38)); target = total / n; cur, parts = [], []
            for i, (tk, ts) in enumerate(toks):
                cur.append((tk, ts)); Ln = len(" ".join(q for q, _ in cur)); rest = len(" ".join(q for q, _ in toks[i + 1:]))
                if (i in brk) if forced else (len(parts) < n - 1 and rest >= 10 and (Ln >= target - 3 or (tk[-1] in ",.?!:" and Ln >= target * 0.55))): parts.append(cur); cur = []
            if cur: parts.append(cur)
            for p in parts: out.append([p[0][1], None, " ".join(q for q, _ in p), cu["end"]])
        for i, o in enumerate(out): o[1] = out[i + 1][0] if i + 1 < len(out) and out[i + 1][0] - o[3] < 0.5 else o[3] + 0.35
        return out

    def _chunks_words(self):
        out = []
        for cu in self.D["cues"]:
            ws = cu["words"]; total = len(" ".join(w["text"] for w in ws)); n = max(1, math.ceil(total / 38)); target = total / n; cur, parts = [], []
            for i, w in enumerate(ws):
                cur.append(w); L = len(" ".join(q["text"] for q in cur)); rest = len(" ".join(q["text"] for q in ws[i + 1:]))
                if len(parts) < n - 1 and rest >= 10 and (L >= target - 3 or (w["text"][-1] in ",.?!" and L >= target * 0.55)): parts.append(cur); cur = []
            if cur: parts.append(cur)
            for p in parts: out.append([p[0]["start"], None, " ".join(q["text"] for q in p), cu["end"]])
        for i, o in enumerate(out): o[1] = out[i + 1][0] if i + 1 < len(out) and out[i + 1][0] - o[3] < 0.5 else o[3] + 0.35
        return out

    def subtitle(self, c, t):
        for a, b, s, _ in self.CHUNKS:
            if a - 0.06 <= t < b - 0.06:
                im = text(s, 46, NAVY, 700); w = im.width() / 2 + 34; c.drawRRect(RR(W / 2 - w, 942, W / 2 + w, 1022, 18), F(CREAM, 235)); put(c, im, W / 2, 982)
        label(c, "Simplified example · not tax advice", W / 2, 1052, 22, NAVY, 600, a=0.6)

    def render(self, t, k):
        surf = skia.Surface(W, H); c = surf.getCanvas(); t0, t1 = self.CUT[k], self.CUT[k + 1]; z0, zx, zy = self.ZOOM[k]
        z = z0 * (1 + 0.025 * lin(t, t0, t1)); c.save(); zoom(c, z, zx, zy); self.SCENES[k](c, t); c.restore(); v = t - t0
        if k > 0 and v < 0.12: c.drawRect(R(0, 0, W, H), F(CREAM, 150 * (1 - v / 0.12)))
        self.chip_layer(c, t); self.subtitle(c, t)
        return surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

    def frame(self, t):
        k = self.scene_of(t); acc = np.zeros((H, W, 4), np.float32)
        for d in self.SUB: acc += self.render(clamp(t + d, self.CUT[k], self.CUT[k + 1] - 1e-4), k)
        return (acc / len(self.SUB) + 0.5).astype(np.uint8)

    # ------------------------------------------------------------------ short (9:16)
    @staticmethod
    def wrap(s, size, maxw, wght=700):
        ws = s.split(); lines, cur = [], []
        for w in ws:
            if cur and text(" ".join(cur + [w]), size, NAVY, wght).width() > maxw: lines.append(" ".join(cur)); cur = [w]
            else: cur.append(w)
        if cur: lines.append(" ".join(cur))
        if len(lines) == 2:
            best = None
            for i in range(1, len(ws)):
                a, b = " ".join(ws[:i]), " ".join(ws[i:]); wa, wb = text(a, size, NAVY, wght).width(), text(b, size, NAVY, wght).width()
                if max(wa, wb) <= maxw and (best is None or max(wa, wb) < best[0]): best = (max(wa, wb), [a, b])
            if best: lines = best[1]
        return lines

    def chips_short(self, c, t):
        for a, b, txt in self.CHIPS:
            if a <= t < b:
                k = E("out", (t - a) / 0.25) * (1 - E("io", (t - (b - 0.15)) / 0.15)); lines = self.wrap(txt, 30, 900); ims = [text(s, 30, NAVY, 700) for s in lines]
                w = max(im.width() for im in ims) / 2 + 26; h = 40 * len(ims) + 20; y0 = 140 - 12 * (1 - k)
                c.drawRRect(RR(self.VW / 2 - w, y0, self.VW / 2 + w, y0 + h, 24), F(WHITE, 240 * k)); c.drawRRect(RR(self.VW / 2 - w, y0, self.VW / 2 + w, y0 + h, 24), S(NAVY, 4, 255 * k))
                for i, im in enumerate(ims): put(c, im, self.VW / 2, y0 + 30 + 40 * i, a=k)

    def subtitle_short(self, c, t):
        for cu in self.D["cues"]:
            if cu["id"] == "c0": continue                                           # the title is on screen as the title card
            if cu["start"] - 0.06 <= t < cu["end"] + 0.12:
                lines = self.wrap(self.SHOW[cu["id"]], 48, self.VW - 220); ims = [text(s, 48, NAVY, 700) for s in lines]; w = max(im.width() for im in ims) / 2 + 30; h = 64 * len(ims)
                c.drawRRect(RR(self.VW / 2 - w, 1372 - h / 2 - 14, self.VW / 2 + w, 1372 + h / 2 + 14, 18), F(CREAM, 238))
                for i, im in enumerate(ims): put(c, im, self.VW / 2, 1372 - h / 2 + 32 + 64 * i)
        label(c, "Simplified example · not tax advice", self.VW / 2, 1478, 26, NAVY, 600, a=0.65)

    def render_short(self, t, k):
        surf = skia.Surface(self.VW, self.VH); c = surf.getCanvas(); z, zx, zy = self.cam(t)
        c.save(); c.translate(zx, zy); c.scale(z, z); c.translate(-zx, -zy); self.SCENES[k](c, t); c.restore()
        v = t - self.CUT[k]
        if k > 0 and v < 0.12: c.drawRect(R(0, 0, self.VW, self.VH), F(CREAM, 150 * (1 - v / 0.12)))
        self.chips_short(c, t); self.subtitle_short(c, t); self.title_card(c, t); self.end_plate(c, t)
        if self.HOOK_TAG: plate(c, self.HOOK_TAG, 540, 1610, 54, CORAL, CREAM, 1.0, 0)
        return surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

    def frame_short(self, t):
        k = self.scene_of(t); acc = np.zeros((self.VH, self.VW, 4), np.float32)
        for d in self.SUB: acc += self.render_short(clamp(t + d, self.CUT[k], self.CUT[k + 1] - 1e-4), k)
        return (acc / len(self.SUB) + 0.5).astype(np.uint8)

    # ------------------------------------------------------------------ command line (run in the part's build folder, or anywhere: outputs go to OUT)
    def cli(self, events, argv=None):
        argv = sys.argv if argv is None else argv; mode = argv[1]; DUR, FPS = self.DUR, self.FPS
        w_, h_ = (self.VW, self.VH) if self.layout == "short" else (W, H)
        if mode == "n": print(round(DUR * FPS))
        elif mode == "cuts":
            print([round(x, 2) for x in self.CUT])
            if self.CHUNKS is not None: print("subs", [(round(a, 2), round(b, 2), s) for a, b, s, _ in self.CHUNKS])
            for a, b, txt, *side in self.CHIPS: print(round(a, 2), round(b, 2), txt)
        elif mode == "events":
            E_ = events(); json.dump(sorted(E_), open(os.path.join(self.OUT, "events.json"), "w")); print(len(E_), "events", round(len(E_) / DUR, 2), "per s")
        elif mode == "test":
            from PIL import Image
            ts_ = [float(a) for a in argv[2:]]
            if self.layout == "short":
                ims = [Image.fromarray(self.render(t, self.scene_of(t))).convert("RGB").resize((360, 640), Image.LANCZOS) for t in ts_]; cols = min(6, len(ims))
                sh = Image.new("RGB", (360 * cols, 640 * ((len(ims) + cols - 1) // cols)), "white"); [sh.paste(im, (360 * (i % cols), 640 * (i // cols))) for i, im in enumerate(ims)]
            else:
                ims = [Image.fromarray(self.frame(t) if os.environ.get("BLUR") else self.render(t, self.scene_of(t))).convert("RGB").resize((960, 540), Image.LANCZOS) for t in ts_]
                sh = Image.new("RGB", (1920, 540 * ((len(ims) + 1) // 2)), "white"); [sh.paste(im, (960 * (i % 2), 540 * (i // 2))) for i, im in enumerate(ims)]
            sh.save(os.environ.get("OUT", "test.jpg"), quality=88); print("ok", ts_)
        elif mode == "full":
            from PIL import Image
            t = float(argv[2]); Image.fromarray(self.render(t, self.scene_of(t))).convert("RGB").save(os.environ.get("OUT", "full.png")); print("ok")
        elif mode in ("chunk", "seg"):
            if mode == "chunk": i, n, out = int(argv[2]), int(argv[3]), argv[4]; N = round(DUR * FPS); a, b = N * i // n, N * (i + 1) // n; crf = "17"
            else: a_, b_, out = float(argv[2]), float(argv[3]), argv[4]; a, b = round(a_ * FPS), round(b_ * FPS); crf = "18"   # a time range only (Short: hook comparison)
            p = subprocess.Popen(x264(w_, h_, FPS, crf, out), stdin=subprocess.PIPE)
            for q in range(a, b): p.stdin.write(self.frame(q / FPS).tobytes())
            p.stdin.close(); p.wait(); print("done", out, b - a)
        elif mode == "raw":                                                       # frames A..B-1 as raw RGBA on stdout (render in steps; the encoder reads them later)
            a, b = int(argv[2]), int(argv[3]); o = sys.stdout.buffer
            for q in range(a, b): o.write(self.frame(q / FPS).tobytes())
            o.flush()
        elif mode == "enc":                                                       # picture part I of N from raw RGBA frames on stdin (render in steps), the chunk command
            i, n, out = int(argv[2]), int(argv[3]), argv[4]; N = round(DUR * FPS); a, b = N * i // n, N * (i + 1) // n
            subprocess.run(x264(w_, h_, FPS, "17", out), check=True); print("done", out, b - a)
        else: raise SystemExit(f"unknown mode {mode}: n | cuts | events | test T... | full T | chunk I N out.mp4 | seg A B out.mp4 | raw A B | enc I N out.mp4")
