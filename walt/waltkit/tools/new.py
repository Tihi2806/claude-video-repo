"""walt new <episode> <part> ["<what happens in it>"]: the skeleton of a long-form part (16:9 chapter or cold open), Phase 3c.
Makes episodes/<episode>/ when it is missing (episode.json, figures.py, sources.json) and episodes/<episode>/<part>/ (part.json, script.json,
scenes.py). Never writes over a file that exists. The skeleton builds as it is (walt build <episode>/<part>): Walt stands on the floor and says
two placeholder lines, so the build, the checks and the props can be tried before the scenes are written. What is left to write is marked TODO.
Defaults as the approved paycheck chapters: voice D at speed 1.0, gap 0.5, lead 0.5, tail 2.4; align replacement walt's -> waltz."""
import json, os, re, sys, time
from .. import paths

EPISODE = {"title": "TODO: The Anatomy of ...", "out": "walt-{ep}", "join": [], "about": "parts in join order: [[chapter title, part folder], ...]; \"pieces\" only to keep an approved reference"}
FIGURES = '''"""{ep}: every number of the episode and where it comes from (waltkit.facts, Phase 3a). Parts read them: from episodes.{ep}.figures import F (only F).
Each number is opened at its primary source (IRS, SSA, BLS, Fed) before the script; sources.json says where and when."""
from waltkit.facts import Figures
F = Figures(__file__)
# F.src("gross", 1232, "bls-wkyeng")                  a number read at a source (an id in sources.json)
# F.example("k401_rate", 0.05, "%", why="...")         an assumption of the example: the screen says it is an example
# F.const("weeks", 52)                                 a plain number of the arithmetic
# F.calc("ss", "ss_rate × gross")                      computed (rounded half up to cents); chips show the expression: F.exact("ss", src="ssa-cbb")
# F.say("ss", 0, 76)                                   the round figure the voice and the screen use (asserted)
# every source behind F.src: "expires": {{"on": "YYYY-MM-DD", ...}} (the next look) or {{"never": "why"}}; F.done() stops without it
F.done()
'''
SOURCES = {"sources": [], "fields": "id, org, what, cite (as in the description), opened (YYYY-MM-DD); optional url, tag (chip), line (receipt), group (one description bullet); expires (required for every source behind F.src): {on: YYYY-MM-DD (the date of the next look), when, check} or {never: why}"}
SCRIPT = {"speed": 1.0, "gap": 0.5, "lead": 0.5, "tail": 2.4, "cues": [{"id": "c1", "text": "TODO: the first line Walt's narrator says.", "gap": 0.5},
                                                                     {"id": "c2", "text": "TODO: the second line.", "gap": 0.5}]}
SCENES = '''"""{title}, {part}: {what}. 16:9, 60 fps, voice D @ 1.0, long-form tempo, Walt v1.5.
TODO own plot: what only this part does (no video without it: the authenticity list in claude/growth-plan-decisions.md).
Figures: episodes/{ep}/figures.py and sources.json; every number on screen is a figure (walt check {ep}/{part}).
Made by walt new, {date}. usage: walt build {ep}/{part} · walt sheet {ep}/{part} T ... · walt check {ep}/{part}"""
import math, random
import numpy as np
from waltkit.scene import *
from waltkit.marks import T, L, wob, path_of, the_pencil, PENCIL, PAPER2, CAVEAT, ELITE, LORA, LORA_I
from waltkit.props.pencil import Note, Pencil, stroke, loop
from waltkit.props.plate import Plate, numdot, wipe, leader
from waltkit.props.counter import Counter, count, steps
from waltkit.props.receipt import Receipt
from episodes.{ep}.figures import F
film = Film(__file__)
WT, CS, CE, DUR = film.timing(); FPS = film.FPS

# ------------------------------------------------------------------ beats: word times of the voice (WT(cue, word), CS(cue), CE(cue))
CUT = [0.0, DUR]                                                                 # TODO: one entry per scene, e.g. [0.0, CS("c3") - 0.4, DUR]
def scene_of(t): return max(i for i in range(len(CUT) - 1) if t >= CUT[i])
T1 = CS("c1"); T2 = CS("c2")

# ------------------------------------------------------------------ scene 1
WX, WY, WS = 960, 885, 0.92                                                      # Walt: feet on the floor line
def s_one(c, t):
    ground(c)
    walt15(c, WX, WY, WS, A.params(t))

# ------------------------------------------------------------------ Walt
A = Actor("happy", (0.0, 0.0))
A.face(T2 - 0.1, "think", 0.3)

# ------------------------------------------------------------------ registered with the film (chips, subtitles, render: waltkit/film.py)
SCENES = [s_one]
ZOOM = [(1.0, W / 2, 560)]
CHIPS = []                                                                       # (from, to, text), e.g. (T2, CE("c2"), F.exact("ss", src="ssa-cbb"))
film.scenes(CUT, SCENES, ZOOM); film.chips(CHIPS)
CHUNKS, render, frame = film.CHUNKS, film.render, film.frame

def events():
    E_ = [(x, "whoosh") for x in CUT[1:-1]]
    def P_(t_, k="pop"): E_.append((round(t_, 3), k))
    P_(0.08, "thud"); P_(T2 - 0.1, "pop")
    return E_

if __name__ == "__main__": film.cli(events)
'''

def write(p, text, made):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(text); made.append(os.path.relpath(p, paths.ROOT))

def main(a):
    if len(a) < 2: print(__doc__); return 2
    ep, part = a[0], a[1]; what = a[2] if len(a) > 2 else "TODO: what happens in this part"
    for x in (ep, part):
        if not re.fullmatch(r"[a-z][a-z0-9_]*", x): raise SystemExit(f"walt new: {x!r}: lower-case letters, digits and _ only (it is a Python package name)")
    d, pd = os.path.join(paths.EPISODES, ep), os.path.join(paths.EPISODES, ep, part)
    if os.path.exists(os.path.join(pd, "scenes.py")): raise SystemExit(f"walt new: {os.path.relpath(pd, paths.ROOT)} exists; nothing written")
    made = []; E = dict(EPISODE, out=EPISODE["out"].format(ep=ep.replace("_", "-")))
    write(os.path.join(d, "__init__.py"), "", made); write(os.path.join(d, "episode.json"), json.dumps(E, indent=1, ensure_ascii=False) + "\n", made)
    write(os.path.join(d, "figures.py"), FIGURES.format(ep=ep), made); write(os.path.join(d, "sources.json"), json.dumps(SOURCES, indent=1) + "\n", made)
    title = json.load(open(os.path.join(d, "episode.json"))).get("title", ep)
    write(os.path.join(pd, "part.json"), json.dumps({"out": f"walt-{ep}-{part}".replace("_", "-"), "align": [["walt's", "waltz"]]}) + "\n", made)
    write(os.path.join(pd, "script.json"), json.dumps(SCRIPT, indent=1, ensure_ascii=False) + "\n", made)
    write(os.path.join(pd, "scenes.py"), SCENES.format(ep=ep, part=part, what=what, title=title, date=time.strftime("%Y-%m-%d")), made)
    print("walt new: " + ", ".join(made)); print(f"next: write script.json, figures.py and sources.json, then walt build {ep}/{part} and walt check {ep}/{part}"); return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
