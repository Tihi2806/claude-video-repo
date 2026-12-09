"""approve-new-episode, nalaz 1: walt approve <episode> for the joined film of a new episode. Every replacement asserts that its old text is there once.
usage: python3 edit.py <walt root>"""
import os, sys
W = sys.argv[1]
def sub(rel, pairs):
    p = os.path.join(W, rel); s = open(p).read()
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:80]); s = s.replace(old, new)
    open(p, "w").write(s); print("edited", rel, len(pairs))

sub("waltkit/join.py", [
('''usage: python3 -m waltkit.join <episode>   -> build/<episode>/final/<out>.mp4, parts.json (start of every part), join.json (MD5 and checks)"""''',
'''join.json also keeps "inputs" (input_record: the join list, every part's out/pic.mp4 and out/mix.wav, join.py, checks/frames.py, FPS, the
encoder), so walt approve <episode> can tell that walt join would not run now (why) before a joined film goes into the reference (9.12.2026).
usage: python3 -m waltkit.join <episode>   -> build/<episode>/final/<out>.mp4, parts.json (start of every part), join.json (MD5, checks, inputs)"""'''),
('''def join(episode):
''',
'''JOIN_ENV = ("name", "ffmpeg", "x264_threads", "numpy", "soundfile")                     # what the re-encoded heads and the joined sound depend on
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
'''),
('''os.makedirs(F, exist_ok=True); t_start = time.time()
''',
'''os.makedirs(F, exist_ok=True); t_start = time.time(); inputs = input_record(episode)
'''),
('''"seconds_to_join": round(time.time() - t_start, 1)}''',
'''"seconds_to_join": round(time.time() - t_start, 1), "inputs": inputs}'''),
])

sub("waltkit/verify.py", [
('''  walt approve <episode> "<the CEO's sentence>" [--date ...]
                                            the joined film and every part: only if verify says "same" for all of it"""''',
'''  walt approve <episode> "<the CEO's sentence>" [--date ...]
                                            the joined film. A reference without one (a new episode; approve-new-episode, 9.12.2026): every
                                            part of episode.json "join" is in the reference and the same on disk, walt build <episode>/<part>
                                            --dry says "unchanged" for each, and walt join would not run (waltkit.join.why: join.json's inputs
                                            the same now, its files on disk with its MD5). Then the film goes in from build/<episode>/final/
                                            join.json with a history entry, and the approval into the reference and the joined parts' build.json.
                                            A reference with a film (paycheck): only if verify says "same" for all of it"""'''),
('''def approve(target, sentence, date=None):
''',
'''def approve_film(ep, sentence, date=None):
    """the joined film of an episode whose reference has none yet (a new episode)"""
    from .join import why as join_why, outputs as join_outputs
    date = date or time.strftime("%Y-%m-%d %H:%M %Z"); p = ref_path(ep); rp = os.path.relpath(p, paths.ROOT)
    E = json.load(open(os.path.join(paths.EPISODES, ep, "episode.json"))); parts = [d for _, d in E.get("join", [])]
    if not parts: raise SystemExit(f"walt approve: episodes/{ep}/episode.json has no \\"join\\". Nothing approved.")
    out = [d for d in parts if d not in (json.load(open(p))["parts"] if os.path.exists(p) else {})]
    if out: raise SystemExit(f"walt approve: {', '.join(out)} not in {rp}: every part of the film is approved first (walt approve {ep}/<part> \\"...\\"). Nothing approved.")
    bad, R = verify(ep, parts, quiet=True)
    if bad: raise SystemExit(f"walt verify {ep} {' '.join(parts)} finds {bad} files not the same: approve the changed parts first. Nothing approved.")
    runs = [(d, ph, w) for d in parts for ph, w in dry(ep, d)[1]]
    if runs: raise SystemExit("walt approve: walt build --dry does not say \\"unchanged\\" for every phase:\\n" + "".join(f"  {ep}/{d} [{ph}] would run: {w}\\n" for d, ph, w in runs)
                              + "Build and approve those parts first. Nothing approved.")
    w = join_why(ep)
    if w: raise SystemExit(f"walt approve: walt join {ep} would run: {w}. Join first (walt join {ep}). Nothing approved.")
    J = json.load(open(os.path.join(paths.BUILD, ep, "final", "join.json"))); files = {f"final/{f}": h for f, h in join_outputs(J).items()}
    R["join"] = {**files, **{k: J[k] for k in ("frames", "seconds", "largest_step", "copied_packets_same", "head_frames_decoded_same")},
                 "starts": {q["folder"]: q["start"] for q in J["parts"]}}
    R.setdefault("history", []).append({"date": date, "what": "the joined film into the reference (walt approve)", "by": "CEO", "sentence": sentence,
                                        "changed": {"join": {f: [None, m] for f, m in files.items()}}})
    a = {"what": ep, "date": date, "by": "CEO", "sentence": sentence, "md5": files}
    R.setdefault("approved", []).append(a); _write(p, R)
    for d in parts:
        bj = os.path.join(paths.build_dir(ep, d), "build.json"); B = json.load(open(bj)); B.setdefault("approved", []).append(a); _write(bj, B)
    print(f"join: into {rp}, {len(files)} files ({J['frames']} frames, {J['seconds']} s)" + "".join(f"\\n      {f}: {m[:8]}" for f, m in files.items()))
    print("approved:", ep, date, "|", sentence)

def approve(target, sentence, date=None):
'''),
('''    if part: return approve_part(ep, part, sentence, date)
''',
'''    if part: return approve_part(ep, part, sentence, date)
    if not os.path.exists(ref_path(ep)) or "join" not in load(ep): return approve_film(ep, sentence, date)       # a new episode's first film
'''),
])

sub("walt", [
('''#                                       new reference/<env>.json) goes in, a changed part gets the new MD5 and a history entry
''',
'''#                                       new reference/<env>.json) goes in, a changed part gets the new MD5 and a history entry;
#                                       the film (<episode>): a reference without one takes it from build/<episode>/final/join.json, only when
#                                       every part of the join is approved, the same on disk and unchanged (--dry), and walt join would not run
'''),
])
