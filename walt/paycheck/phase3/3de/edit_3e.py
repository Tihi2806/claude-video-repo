"""Phase 3e: the kit code no film reaches goes out of waltkit (claude/waltkit-plan-2026-12-08.md, 3e). Run once from ~/walt:
  python3 paycheck/phase3/3de/edit_3e.py
- waltkit/draw.py: the pilot's walt() (rig.walt15 draws Walt).
- waltkit/rig2.py: everything rig.py does not take from rig v2.1 (closure of its 11 imports, rig2_closure.py): walt2(), DEFAULT, the body
  sizes, the v2.1 gloves (hand, HANDS, _finger, _finger_path, _pol, _rr), brow, mouth, shoe, bill2, hose_c and their colours.
- waltkit/__init__.py: the docstring (rig2 and compat/ as they now are).
Every removal is a top-level node found by name in the AST, with an assert on its first line; the section headers that would head nothing go
with them. compat/ (old names for Phase 1) is moved out by the shell (mv), not here."""
import ast, os, sys
ROOT = os.getcwd(); assert os.path.isdir(os.path.join(ROOT, "waltkit")), "run from ~/walt"

def cut(path, names, headers, swaps, doc):
    src = open(path).read(); lines = src.split("\n"); t = ast.parse(src); drop = set()
    found = set()
    for n in t.body:
        nm = getattr(n, "name", None)
        if nm is None and isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name): nm = n.targets[0].id
        if nm is None and isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple): nm = ",".join(x.id for x in n.targets[0].elts)
        if nm in names:
            first = lines[n.lineno - 1]; assert first.startswith(names[nm]), (path, nm, first[:60]); found.add(nm)
            drop.update(range(n.lineno - 1, n.end_lineno))
    assert found == set(names), (path, set(names) - found)
    for h in headers:
        i = [k for k, x in enumerate(lines) if x.startswith(h)]; assert len(i) == 1, (path, h, i); drop.add(i[0])
    for old, new in swaps:
        i = [k for k, x in enumerate(lines) if x == old]; assert len(i) == 1, (path, old); lines[i[0]] = new
    d0, d1 = t.body[0].lineno, t.body[0].end_lineno                          # the module docstring (lines d0..d1, 1-based) -> doc
    assert isinstance(t.body[0], ast.Expr) and lines[d0 - 1].startswith('"""') and not (drop & set(range(d0 - 1, d1)))
    out = [doc if k == d0 - 1 else x for k, x in enumerate(lines) if k not in drop and not (d0 - 1 < k < d1)]
    txt = "\n".join(out)
    while "\n\n\n\n" in txt: txt = txt.replace("\n\n\n\n", "\n\n\n")
    txt = txt.rstrip("\n") + "\n"; ast.parse(txt); open(path, "w").write(txt)
    print(f"{os.path.relpath(path, ROOT)}: {len(src)} -> {len(txt)} bytes, {len(found)} definitions out")

cut(os.path.join(ROOT, "waltkit/draw.py"), {"walt": "def walt(c, x, y, s=1.0, t=0.0, fat=1.0"}, [], [],
    '"""[waltkit.draw = waltlib.py, moved as it is (Phase 1); only the Montserrat path changed: the package carries the font. Phase 3e: the pilot\'s\n'
    'walt() is out; no film reached it (rig.walt15 draws Walt).]\n'
    'Walt look B drawing kit (from the pilot, claude/walt-cartoon/pilot/walt_pilot.py) + new: arm() for the taker hands and the owner\'s hand."""')

cut(os.path.join(ROOT, "waltkit/rig2.py"),
    {"TAN_L,TAN,BAND,BACK,INSIDE,TAB,STI": "TAN_L, TAN, BAND, BACK, INSIDE, TAB, STI = ", "SHOE_HI": "SHOE_HI = ",
     "_rr": "def _rr(", "_pol": "def _pol(", "_finger": "def _finger(", "HANDS": "HANDS = {", "_finger_path": "def _finger_path(",
     "hand": "def hand(", "hose_c": "def hose_c(", "shoe": "def shoe(", "brow": "def brow(", "mouth": "def mouth(", "bill2": "def bill2(",
     "DEFAULT": "DEFAULT = dict(", "BW,BH,LEG,ARM_L,LEG_L": "BW, BH, LEG, ARM_L, LEG_L = ", "walt2": "def walt2("},
    ["# ------------------------------------------------------------------ gloves", "# ------------------------------------------------------------------ limbs",
     "# ------------------------------------------------------------------ bills", "# ------------------------------------------------------------------ Walt"],
    [('GLOVE, GLOVE_SH, MOUTH, TONGUE, EYEW = "#F8F3E8", "#DCD0BA", "#4A1C22", "#E07562", "#FFFDF7"', 'EYEW = "#FFFDF7"')],
    '"""[waltkit.rig2: what rig.py (Walt v1.5) takes from rig v2.1 (walt2.py): FACES, FACE_KEYS, face_side(), eye(), toon(), mixc() and the path\n'
    'helpers they use. The rest of rig v2.1 (walt2(), DEFAULT, body sizes, the v2.1 gloves hand(), brow(), mouth(), shoe(), bill2(), hose_c() and\n'
    'their colours) no film reached: out in Phase 3e; the whole file is in paycheck/phase3/3de/before/ and in git history.]\n'
    'Walt rig v2.1 (2.12.2026). Look B. Reference: the CEO\'s Gemini avatars; drawn entirely in code.\n'
    'Here: eyelids (blink, skeptical, worried, smiling eyes) and the expressions (FACES: brows, lids, pupils, mouth names) that rig.py draws."""')

cut(os.path.join(ROOT, "waltkit/__init__.py"), {}, [], [],
    '"""waltkit: the shared code of the Walt films (Wallet Anatomy). Phase 1 of claude/waltkit-plan-2026-12-08.md: the old kit moved here as it was;\n'
    'Phase 3e: the code no film reached is out (the pilot\'s walt(), rig v2.1 apart from the eyes and faces, compat/).\n'
    'draw (waltlib) · rig (walt15) · rig2 (the eyes and faces rig uses) · anim (anim15) · marks (identity) · film (load, subtitles, chips, render, CLI)\n'
    'voice (tts_d) · align (align_fix) · sound · build (build_part.sh) · join · checks/ (the proof ladder and the old scans)."""')
