"""Phase 1: the four align scripts become one waltkit/align.py; the word replacements become the part's data. Asserted:
the four copies differ only in the chain of .replace() on two lines, and each chain is exactly the list given for that part.
usage: python3 phase1_align.py <paycheck/orig folder> <waltkit folder>"""
import os, re, sys
O, WK = sys.argv[1], sys.argv[2]
L12 = 'text = re.sub(r"[^a-z\' ]", "", cu["text"].lower().replace("-", " ")).strip()'
L20 = 'wt = re.sub(r"[^a-z\']", "", x["text"].lower().split("-")[0])'
CHAINS = {"ch1/align_fix.py": [("walt's", "waltz")],
          "ch4/align_fix4.py": [("walt's", "waltz"), ("fyka", "mica")],
          "ch5/align_fix5.py": [("walt's", "waltz"), ("wallet's", "wallets")],
          "ch8/align_fix8.py": [("walt's", "waltz"), ("wallet's", "wallets"), ("reefund", "refund")]}
def chain(r): return "".join(f'.replace("{a}", "{b}")' for a, b in r)
base = None
for f, r in CHAINS.items():
    s = open(os.path.join(O, f)).read()
    assert s.count(L12 + chain(r) + "   #") == 1 and s.count(L20 + chain(r) + "\n") == 1, f
    s = s.replace(L12 + chain(r), L12 + "<R>").replace(L20 + chain(r), L20 + "<R>")
    base = base or s; assert s == base, f + " differs from align_fix.py beyond the replacements"
s = open(os.path.join(O, "ch1/align_fix.py")).read()
doc, code = s.split('"""\n', 1); assert doc.startswith('"""')
imp, rest = code.split("\n", 2)[0:2], code.split("\n", 2)[2]
assert imp == ["import json, re, subprocess, sys, wave, os, shutil", "from pocketsphinx import Decoder"], imp
first, rest = rest.split("\n", 1)
assert first == 'cues, voice = (sys.argv + ["cues.json", "voice.wav"])[1:3] if len(sys.argv) > 2 else ((sys.argv[1] if len(sys.argv) > 1 else "cues.json"), "voice.wav")', first
for old, new in [(L12 + chain(CHAINS["ch1/align_fix.py"]), "text = _sub(" + L12[len("text = "):] + ", repl)"),
                 (L20 + chain(CHAINS["ch1/align_fix.py"]), "wt = _sub(" + L20[len("wt = "):] + ", repl)")]:
    assert rest.count(old) == 1, old; rest = rest.replace(old, new)
out = ('"""[waltkit.align = paycheck-ch1/align_fix.py and its copies align_fix4/5/8 (Phase 1). The copies differed only in the words they\n'
       'replace before aligning; that list is now the part\'s data (part.json "align"), applied in order, as the copies chained .replace().\n'
       'usage (in the part\'s build folder): python3 -m waltkit.align part.json [cues.json] [voice.wav]]\n' + doc[3:] + '"""\n'
       + "\n".join(imp) + "\n"
       + "def _sub(s, repl):\n    for a, b in repl: s = s.replace(a, b)\n    return s\n"
       + "def main(cues, voice, repl):\n" + "".join("    " + l if l.strip() else l for l in rest.splitlines(True))
       + '\nif __name__ == "__main__":\n    import json as _json\n    _a = sys.argv[1:] + ["cues.json", "voice.wav"][len(sys.argv) - 2:]\n'
       + '    main(_a[1], _a[2], [tuple(p) for p in _json.load(open(_a[0]))["align"]])\n')
open(os.path.join(WK, "align.py"), "w").write(out); print("wrote align.py")
