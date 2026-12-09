"""waltkit.verify: an episode's files on disk against its reference for this environment, without building anything (Phase 2e).
The reference is episodes/<episode>/reference/<env>.json (env = waltkit.env.name(): mac | cloud): per part the MD5 of every layer
(voice.wav, cues.json, events.json, out/mix.wav, out/c<i>.mp4, out/pic.mp4, out/<film>.mp4), the joined film, the history of every intended
change (what, why, old and new MD5) and the approvals.
  walt verify <episode> [part ...]          same / NOT the same / missing, per layer; exit 1 if anything is not the same. A part the reference
                                            does not know, or nothing checked, is an error (Phase 3); "join" is the joined film
  walt approve <episode>/<part> "<the CEO's sentence>" [--date "YYYY-MM-DD HH:MM"]
                                            a part (nalaz 1 of 3d/3e: also a part of a new episode): only when walt build <episode>/<part> --dry
                                            says "unchanged" for every phase, so the files on disk are the outputs of the code and inputs as
                                            they are now. Makes reference/<env>.json when there is none; a part the reference does not know
                                            goes in with the MD5 on disk; a part whose files differ from the reference gets the new MD5 and a
                                            history entry (what, old and new MD5 per file, the sentence). Then the approval, in the reference
                                            and in the part's build.json
  walt approve <episode> "<the CEO's sentence>" [--date ...]
                                            the joined film. A reference without one (a new episode; approve-new-episode, 9.12.2026): every
                                            part of episode.json "join" is in the reference and the same on disk, walt build <episode>/<part>
                                            --dry says "unchanged" for each, and walt join would not run (waltkit.join.why: join.json's inputs
                                            the same now, its files on disk with its MD5). Then the film goes in from build/<episode>/final/
                                            join.json with a history entry, and the approval into the reference and the joined parts' build.json.
                                            A reference with a film (paycheck): only if verify says "same" for all of it"""
import json, os, sys, time
from . import paths
from .build import md5
from .env import name as env_name

def ref_path(ep, env=None): return os.path.join(paths.EPISODES, ep, "reference", f"{env or env_name()}.json")
def load(ep):
    p = ref_path(ep)
    if not os.path.exists(p): raise SystemExit(f"no reference for this environment ({env_name()}): {p}")
    return json.load(open(p))
def layers(spec): return [k for k in spec if "/" in k or k.endswith((".wav", ".json", ".mp4"))]

def known(R): return list(R["parts"]) + (["join"] if "join" in R else [])
def verify(ep, only=None, quiet=False):
    R = load(ep); rows, bad = [], 0
    unknown = [p for p in (only or []) if p not in known(R)]
    if unknown: raise SystemExit(f"walt verify: {ep} has no part {', '.join(unknown)} in its reference (parts: {' '.join(known(R))}). Nothing checked.")
    for part, spec in R["parts"].items():
        if only and part not in only: continue
        d = paths.build_dir(ep, part); res = []
        for f in layers(spec):
            m = md5(os.path.join(d, f)); ok = m == spec[f]; bad += not ok
            res.append((f, "same" if ok else ("missing" if m is None else f"NOT the same ({m[:8]}, reference {spec[f][:8]})")))
        rows.append((part, res))
    if "join" in R and (not only or "join" in only):
        d = os.path.join(paths.BUILD, ep); res = []
        for f in layers(R["join"]):
            m = md5(os.path.join(d, f)); ok = m == R["join"][f]; bad += not ok
            res.append((f, "same" if ok else ("missing" if m is None else f"NOT the same ({m[:8]}, reference {R['join'][f][:8]})")))
        rows.append(("join", res))
    if not sum(len(res) for _, res in rows): raise SystemExit(f"walt verify: nothing to check for {ep} {' '.join(only or [])}. Not a pass.")
    if not quiet:
        print(f"{ep} against {os.path.relpath(ref_path(ep), paths.ROOT)} ({R['env']['name']})")
        for part, res in rows:
            same = sum(r == "same" for _, r in res); print(f"  {part:<7} {same}/{len(res)} same" + "".join(f"\n      {f}: {r}" for f, r in res if r != "same"))
        print("all the same" if not bad else f"{bad} NOT the same")
    return bad, R

def _write(p, data):
    s = json.dumps(data, indent=1, ensure_ascii=False); open(p, "w").write(s)          # the whole text first: a failed dump leaves the file as it was

def dry(ep, part):
    """walt build <ep>/<part> --dry, every phase: (Part, [(phase, why it would run)]); an empty list = "unchanged" for all phases"""
    from .build import Part, PHASES
    P = Part(f"{ep}/{part}"); return P, [(ph, w) for ph in PHASES for w in [P.why(ph)] if w]
def part_layers(P):
    """the layers of a built part, in phase order: every output of every phase but the voice's word-time estimates (as paycheck's reference)"""
    from .build import PHASES
    return [f for ph in PHASES for f in P.outputs(ph) if f != "cues.est.json"]
def new_reference(ep, date):
    from .env import fingerprint
    e = fingerprint(); h = {"date": date, "what": "reference made by walt approve (the first approved part)", "changed": {}}
    return {"episode": ep, "env": e, "made": date[:10],
            "what": f"{e['name']} reference of {ep}: the MD5 of every layer of every approved part (walt approve). Valid only in this environment.",
            "parts": {}, "history": [h], "approved": []}

def approve_part(ep, part, sentence, date=None):
    target = f"{ep}/{part}"; date = date or time.strftime("%Y-%m-%d %H:%M %Z")
    if not os.path.isfile(os.path.join(paths.source_dir(ep, part), "part.json")):
        raise SystemExit(f"walt approve: {ep} has no part {part} (no episodes/{ep}/{part}/part.json). Nothing approved.")
    bj = os.path.join(paths.build_dir(ep, part), "build.json")
    if not os.path.exists(bj): raise SystemExit(f"walt approve: {target} is not built (no {os.path.relpath(bj, paths.ROOT)}). Nothing approved.")
    P, runs = dry(ep, part)
    if runs: raise SystemExit(f"walt approve: walt build {target} --dry does not say \"unchanged\" for every phase:\n"
                              + "".join(f"  [{ph}] would run: {w}\n" for ph, w in runs) + f"Build it first (walt build {target}). Nothing approved.")
    now = {f: md5(os.path.join(P.out, f)) for f in part_layers(P)}
    missing = [f for f, h in now.items() if h is None]
    if missing: raise SystemExit(f"walt approve: {target}: {', '.join(missing)} missing. Nothing approved.")
    p = ref_path(ep); made = not os.path.exists(p); R = new_reference(ep, date) if made else json.load(open(p))
    old = R["parts"].get(part); h = None
    if old is None:
        R["parts"][part] = dict(now)
        h = {"date": date, "what": f"{part} into the reference (walt approve)", "by": "CEO", "sentence": sentence, "changed": {part: {f: [None, m] for f, m in now.items()}}}
    else:
        diff = {f: [old.get(f), now.get(f)] for f in list(dict.fromkeys(layers(old) + list(now))) if old.get(f) != now.get(f)}
        if diff:
            measured = {k: v for k, v in old.items() if k not in layers(old)}             # frames, raw_every_10th ...: measured on the old files
            R["parts"][part] = dict(now)
            h = {"date": date, "what": f"{part}: {len(diff)} of {len(now)} files changed (walt approve)", "by": "CEO", "sentence": sentence, "changed": {part: diff}}
            if measured: h["dropped"] = {"why": "measured on the old files", part: measured}
            if "join" in R: h["note"] = "the joined film in this reference was made with the old files of this part"
    if h: R.setdefault("history", []).append(h)
    a = {"what": target, "date": date, "by": "CEO", "sentence": sentence, "md5": now}
    R.setdefault("approved", []).append(a)
    os.makedirs(os.path.dirname(p), exist_ok=True); _write(p, R)
    B = json.load(open(bj)); B.setdefault("approved", []).append(a); _write(bj, B)
    rp = os.path.relpath(p, paths.ROOT)
    if made: print(f"new reference: {rp} ({R['env']['name']})")
    if old is None: print(f"{part}: into {rp}, {len(now)} files")
    elif h: print(f"{part}: {len(h['changed'][part])} files changed in {rp}" + "".join(f"\n      {f}: {(o or '-')[:8]} -> {(n or '-')[:8]}" for f, (o, n) in h["changed"][part].items()))
    else: print(f"{part}: {len(now)}/{len(now)} files as in {rp}")
    print("approved:", target, date, "|", sentence)

def approve_film(ep, sentence, date=None):
    """the joined film of an episode whose reference has none yet (a new episode)"""
    from .join import why as join_why, outputs as join_outputs
    date = date or time.strftime("%Y-%m-%d %H:%M %Z"); p = ref_path(ep); rp = os.path.relpath(p, paths.ROOT)
    E = json.load(open(os.path.join(paths.EPISODES, ep, "episode.json"))); parts = [d for _, d in E.get("join", [])]
    if not parts: raise SystemExit(f"walt approve: episodes/{ep}/episode.json has no \"join\". Nothing approved.")
    out = [d for d in parts if d not in (json.load(open(p))["parts"] if os.path.exists(p) else {})]
    if out: raise SystemExit(f"walt approve: {', '.join(out)} not in {rp}: every part of the film is approved first (walt approve {ep}/<part> \"...\"). Nothing approved.")
    bad, R = verify(ep, parts, quiet=True)
    if bad: raise SystemExit(f"walt verify {ep} {' '.join(parts)} finds {bad} files not the same: approve the changed parts first. Nothing approved.")
    runs = [(d, ph, w) for d in parts for ph, w in dry(ep, d)[1]]
    if runs: raise SystemExit("walt approve: walt build --dry does not say \"unchanged\" for every phase:\n" + "".join(f"  {ep}/{d} [{ph}] would run: {w}\n" for d, ph, w in runs)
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
    print(f"join: into {rp}, {len(files)} files ({J['frames']} frames, {J['seconds']} s)" + "".join(f"\n      {f}: {m[:8]}" for f, m in files.items()))
    print("approved:", ep, date, "|", sentence)

def approve(target, sentence, date=None):
    ep, part = (target.split("/") + [None])[:2]
    if part == "join": raise SystemExit(f"the joined film is approved as walt approve {ep} \"...\"")
    if part: return approve_part(ep, part, sentence, date)
    if not os.path.exists(ref_path(ep)) or "join" not in load(ep): return approve_film(ep, sentence, date)       # a new episode's first film
    bad, R = verify(ep, quiet=True)
    if bad: raise SystemExit(f"walt verify {ep} finds {bad} files not the same: approve only what matches its reference")
    spec, base = R.get("join", {}), os.path.join(paths.BUILD, ep)
    a = {"what": target, "date": date or time.strftime("%Y-%m-%d %H:%M %Z"), "by": "CEO", "sentence": sentence, "md5": {f: md5(os.path.join(base, f)) for f in layers(spec)}}
    R.setdefault("approved", []).append(a); json.dump(R, open(ref_path(ep), "w"), indent=1, ensure_ascii=False)
    for p in list(R["parts"]):
        bj = os.path.join(paths.build_dir(ep, p), "build.json")
        if os.path.exists(bj): B = json.load(open(bj)); B.setdefault("approved", []).append(a); json.dump(B, open(bj, "w"), indent=1, ensure_ascii=False)
    print("approved:", target, a["date"], "|", sentence)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "approve":
        d = a[a.index("--date") + 1] if "--date" in a else None; a = [x for i, x in enumerate(a) if x != "--date" and (i == 0 or a[i - 1] != "--date")]
        approve(a[1], a[2], d)
    else: sys.exit(1 if verify(a[0], a[1:] or None)[0] else 0)
