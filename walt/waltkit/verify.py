"""waltkit.verify: an episode's files on disk against its reference for this environment, without building anything (Phase 2e).
The reference is episodes/<episode>/reference/<env>.json (env = waltkit.env.name(): mac | cloud): per part the MD5 of every layer
(voice.wav, cues.json, events.json, out/mix.wav, out/c<i>.mp4, out/pic.mp4, out/<film>.mp4), the joined film, the history of every intended
change (what, why, old and new MD5) and the approvals.
  walt verify <episode> [part ...]          same / NOT the same / missing, per layer; exit 1 if anything is not the same. A part the reference
                                            does not know, or nothing checked, is an error (Phase 3); "join" is the joined film
  walt approve <episode>[/<part>] "<the CEO's sentence>" [--date "YYYY-MM-DD HH:MM"]
                                            records the approval with the MD5 now on disk (only if verify says "same" for what is approved)
                                            in the reference and in the part's build.json"""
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

def approve(target, sentence, date=None):
    ep, part = (target.split("/") + [None])[:2]
    if part == "join": raise SystemExit(f"the joined film is approved as walt approve {ep} \"...\"")
    bad, R = verify(ep, [part] if part else None, quiet=True)
    if bad: raise SystemExit(f"walt verify {ep} finds {bad} files not the same: approve only what matches its reference")
    spec = R["parts"][part] if part else R.get("join", {}); base = paths.build_dir(ep, part) if part else os.path.join(paths.BUILD, ep)
    a = {"what": target, "date": date or time.strftime("%Y-%m-%d %H:%M %Z"), "by": "CEO", "sentence": sentence, "md5": {f: md5(os.path.join(base, f)) for f in layers(spec)}}
    R.setdefault("approved", []).append(a); json.dump(R, open(ref_path(ep), "w"), indent=1, ensure_ascii=False)
    for p in ([part] if part else list(R["parts"])):
        bj = os.path.join(paths.build_dir(ep, p), "build.json")
        if os.path.exists(bj): B = json.load(open(bj)); B.setdefault("approved", []).append(a); json.dump(B, open(bj, "w"), indent=1, ensure_ascii=False)
    print("approved:", target, a["date"], "|", sentence)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "approve":
        d = a[a.index("--date") + 1] if "--date" in a else None; a = [x for i, x in enumerate(a) if x != "--date" and (i == 0 or a[i - 1] != "--date")]
        approve(a[1], a[2], d)
    else: sys.exit(1 if verify(a[0], a[1:] or None)[0] else 0)
