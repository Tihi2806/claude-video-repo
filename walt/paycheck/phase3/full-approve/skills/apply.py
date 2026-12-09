import json, sys
LONG = [
("""    - Nothing is rebuilt to prove a part. `./walt verify <episode>` checks every layer of every part on disk against the approved MD5 in `episodes/<episode>/reference/<env>.json`; "all the same" means the approved files are what goes into the film.
    - `./walt approve <episode>/<part> "<the owner's sentence>"` records an approval with the MD5 on disk, but only for a part the reference already holds. A new episode has no reference yet and no `walt` command makes one: tell the owner before the first join. Until then, compare the MD5 in `build.json` with the ones in the part's notes, and `./walt build <episode>/<part> --dry` must say "unchanged" for every phase.
""",
"""    - Every part goes into the reference first: `./walt approve <episode>/<part> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`, with the owner's sentence from the part's notes and his time (CET; without `--date` the date is the VM's UTC). It works only when `./walt build <episode>/<part> --dry` says "unchanged" for every phase, so what goes in is what the code and inputs make now. It makes `episodes/<episode>/reference/<env>.json` for a new episode, adds a part the reference does not hold, gives a changed part its new MD5 with a history entry, and writes the approval into the reference and the part's `build.json`. If it refuses, it names the phase that would run: build, show the owner, approve again.
    - Nothing is rebuilt to prove a part. `./walt verify <episode>` checks every layer of every part on disk against the approved MD5 in `episodes/<episode>/reference/<env>.json`; "all the same" means the approved files are what goes into the film.
"""),
("""    - Deliver the full file, a 720p copy for the phone and the start time of every chapter; write `claude/walt-cartoon/<episode>-join-notes.md` with the 9-point check for the whole episode.
""",
"""    - Deliver the full file, a 720p copy for the phone and the start time of every chapter; write `claude/walt-cartoon/<episode>-join-notes.md` with the 9-point check for the whole episode.
    - When the owner approves the whole film: `./walt approve <episode> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`. For a new episode the film goes into the reference from `build/<episode>/final/join.json`, only when every part of `episode.json` "join" is in the reference and the same on disk, `--dry` says "unchanged" for each, and `walt join` would not run (`join.json` keeps what the film was joined from). Then `./walt verify <episode>` checks the film too (`join 3/3 same`). Once the film is in the reference, `walt approve <episode>` does not replace it: a part changed after that blocks a new approval of the film; tell the owner.
"""),
]
SHORT = [
("""    - Put every owner decision into `claude/growth-plan-decisions.md`, once per block of work, not after every message.

## Lessons from Short #1
""",
"""    - Put every owner decision into `claude/growth-plan-decisions.md`, once per block of work, not after every message.
11. **Approve (when the owner approves the Short).** `./walt approve <episode>/<name> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`, with his sentence and his time (CET; without `--date` the date is the VM's UTC).
    - It works only when `./walt build <episode>/<name> --dry` says "unchanged" for every phase, so what goes in is what the code and inputs make now. If it refuses, it names the phase that would run: build, show the owner, approve again.
    - It makes `episodes/<episode>/reference/<env>.json` when there is none, adds the Short or gives a changed Short its new MD5 with a history entry, and writes the approval into the reference and the Short's `build.json`.
    - Then `./walt verify <episode> <name>` says "8/8 same"; put the MD5 of the film into the notes. A later change is an edit of the Short's own files, a build and a new approval.

## Lessons from Short #1
"""),
]
for name, edits in (("walt-long", LONG), ("walt-short", SHORT)):
    s = open(f"{name}.before.md").read()
    for o, n in edits: assert s.count(o) == 1, (name, o[:60]); s = s.replace(o, n)
    open(f"{name}.after.md", "w").write(s); json.dump([{"old_string": o, "new_string": n} for o, n in edits], open(f"{name}.edits.json", "w"), indent=1, ensure_ascii=False)
    print(name, "ok", len(s))
