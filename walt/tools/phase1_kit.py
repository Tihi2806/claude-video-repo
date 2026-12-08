"""Phase 1b: move the old kit into waltkit as it is. Every replacement is asserted (the old text must occur exactly once).
usage: python3 phase1_kit.py <old kit folder> <waltkit folder>
Old kit = the 7 files of claude/walt-cartoon/ (coldopen-v2/waltlib.py, rig-v2/walt2.py, rig-v15/walt15.py, short1/anim15.py, identity/identity.py,
coldopen-v2/tts_d.py, rig-v2/sound.py). What changes in each file is listed below; nothing else is touched."""
import os, sys
KIT, WK = sys.argv[1], sys.argv[2]

def move(src, dst, edits, head):
    s = open(os.path.join(KIT, src)).read()
    for old, new in edits:
        n = s.count(old); assert n == 1, (src, n, old[:80]); s = s.replace(old, new)
    assert s.startswith('"""'); s = '"""' + head + "\n" + s[3:]
    open(os.path.join(WK, dst), "w").write(s); print("moved", src, "->", dst, len(edits), "edits")

# draw.py = waltlib.py: Montserrat from the package (on the Mac VM it was redirected by sitecustomize.py)
move("waltlib.py", "draw.py", [
    ('MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"',
     'from . import paths as _paths\nMONT = _paths.FONTS + "/Montserrat[wght].ttf"')],
    "[waltkit.draw = waltlib.py, moved as it is (Phase 1); only the Montserrat path changed: the package carries the font.]")
# rig2.py = walt2.py: rig v2.1; rig.py takes the eyes and faces from it. Kept apart: both files define GLOVE, GLOVE_SH, HANDS with other values.
move("walt2.py", "rig2.py", [("from waltlib import *", "from .draw import *")],
    "[waltkit.rig2 = walt2.py, moved as it is (Phase 1). rig.py takes FACES, eye(), toon() ... from here; the rest (walt2(), shoe, mouth, bill2, hose_c) no film reaches: out in Phase 3e.]")
move("walt15.py", "rig.py", [("from waltlib import *", "from .draw import *"),
    ("from walt2 import FACES, FACE_KEYS", "from .rig2 import FACES, FACE_KEYS")],
    "[waltkit.rig = walt15.py, moved as it is (Phase 1).]")
move("anim15.py", "anim.py", [("from walt15 import *", "from .rig import *")],
    "[waltkit.anim = anim15.py, moved as it is (Phase 1).]")
# marks.py = identity.py: imports from the package; Caveat, Special Elite and Lora from the package (FONTS still overrides Caveat and Special Elite)
move("identity.py", "marks.py", [
    ('KIT = os.environ.get("KIT", "/home/claude/kit"); FONTS = os.environ.get("FONTS", "/home/claude/fonts"); OUT = os.environ.get("OUT", "/home/claude/out")\nsys.path.insert(0, KIT)\n',
     'from . import paths as _paths\nFONTS = os.environ.get("FONTS", _paths.FONTS); OUT = os.environ.get("OUT", "/home/claude/out")\n'),
    ("from waltlib import *", "from .draw import *"), ("from walt15 import walt15", "from .rig import walt15"),
    ('LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"; LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"',
     'LORA = _paths.FONTS + "/Lora-Variable.ttf"; LORA_I = _paths.FONTS + "/Lora-Italic-Variable.ttf"')],
    "[waltkit.marks = identity.py, moved as it is (Phase 1); fonts from the package, imports from the package.]")

# voice.py = tts_d.py: the module-level run becomes main(script, out); the models come from paths.MODELS, the output goes to `out`
s = open(os.path.join(KIT, "tts_d.py")).read()
pre, rest = s.split("HERE = os.path.dirname(os.path.abspath(__file__))\n"); assert pre.count("from parselmouth.praat import call\n") == 1
cfg, rest = rest.split("\ndef trim(", 1)
assert cfg == ('S = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "script.json")))\n'
               'k = Kokoro(os.path.join(HERE, "models/kokoro-v1.0.onnx"), os.path.join(HERE, "models/voices-v1.0.bin"))\n'
               'SR, LEAD, GAP, WIDEN = 24000, S.get("lead", 0.30), S["gap"], 1.35\n'
               'STYLE = (k.get_voice_style("am_puck") + k.get_voice_style("am_fenrir")) / 2\n'), cfg
funcs, run = ("\ndef trim(" + rest).split("\nparts, cues, t = ", 1); run = "parts, cues, t = " + run
for old, new in [('sf.write(os.path.join(HERE, "voice.wav"), y2, SR)', 'sf.write(os.path.join(out, "voice.wav"), y2, SR)'),
                 ('open(os.path.join(HERE, "cues.json"), "w"), indent=1)', 'open(os.path.join(out, "cues.json"), "w"), indent=1)')]:
    assert run.count(old) == 1, old; run = run.replace(old, new)
body = ('def main(script, out):\n'
        '    S = json.load(open(script))\n'
        '    k = Kokoro(os.path.join(_paths.MODELS, "kokoro-v1.0.onnx"), os.path.join(_paths.MODELS, "voices-v1.0.bin"))\n'
        '    LEAD, GAP = S.get("lead", 0.30), S["gap"]\n'
        '    STYLE = (k.get_voice_style("am_puck") + k.get_voice_style("am_fenrir")) / 2\n'
        + "".join("    " + l if l.strip() else l for l in run.splitlines(True)))
v = ('"""[waltkit.voice = tts_d.py, moved as it is (Phase 1): the run is main(script, out); models from paths.MODELS; voice.wav and cues.json go to `out`.\n'
     'usage: python3 -m waltkit.voice script.json [out folder, default: here]]\n' + pre[3:]
     + 'from . import paths as _paths\nSR, WIDEN = 24000, 1.35\n' + funcs + "\n" + body
     + '\nif __name__ == "__main__": main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.getcwd())\n')
open(os.path.join(WK, "voice.py"), "w").write(v); print("moved tts_d.py -> voice.py")

# sound.py: the module-level run becomes main() (it still works in the current folder: voice.wav, events.json -> out/mix.wav)
s = open(os.path.join(KIT, "sound.py")).read(); doc, code = s.split('"""\n', 1); assert doc.startswith('"""'); doc = doc[3:]
imp, run = code.split("\n", 1); assert imp == "import json, numpy as np, soundfile as sf, subprocess, os"
v = ('"""[waltkit.sound = rig-v2/sound.py, moved as it is (Phase 1): the run is main(). usage (in the part\'s build folder): python3 -m waltkit.sound]\n'
     + doc + '"""\n' + imp + "\ndef main():\n" + "".join("    " + l if l.strip() else l for l in run.splitlines(True))
     + '\nif __name__ == "__main__": main()\n')
open(os.path.join(WK, "sound.py"), "w").write(v); print("moved sound.py -> sound.py")
