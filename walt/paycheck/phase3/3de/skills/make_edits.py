"""Phase 3d: edits to the walt-long and walt-short skills (steps 1, 5, 8, 11 become walt commands; rebuild-for-MD5 and patches go out;
file references that step 1 makes stale follow). Every old text is taken from the current SKILL.md by line range, checked by its first words,
and must occur exactly once. Writes <name>.new.md and <name>.edits.json."""
import json, sys
D = "/home/claude/skills/"

def block(lines, a, b, starts):
    s = "\n".join(lines[a - 1:b]); assert s.startswith(starts), (a, s[:80]); return s

def apply(name, edits):
    src = open(D + name + ".orig.md").read(); out = src
    for e in edits:
        assert out.count(e["old_string"]) == 1, (name, e["old_string"][:80], out.count(e["old_string"]))
        out = out.replace(e["old_string"], e["new_string"])
    open(D + name + ".new.md", "w").write(out); json.dump(edits, open(D + name + ".edits.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(src), "->", len(out), "bytes,", len(edits), "edits")

CODE_COMMON = """  - `walt`: `setup`, `new`, `sheet`, `build`, `check`, `facts`, `verify`, `approve`, `join`, `py`; `./walt` alone lists them.
  - `waltkit/`: `draw.py` (look B), `rig.py` (Walt v1.5, `walt15`), `anim.py` (`Actor`, the motion engine), `marks.py` (the identity marks: `pencil()`, `loop()`, `arrow()`, `the_pencil()`, the atlas plate `p1()`, the receipt `p4()`), `film.py` (the 16:9 and 9:16 frame: cuts, zoom, flash, blur, subtitles, chips, render, the modes `events`, `test`, `full`, `chunk`), `voice.py` (voice D), `align.py`, `sound.py`, `build.py`, `join.py`, `verify.py`, `checks/`; `props/` (pencil note, plate, receipt, counter) and `facts/` (figures and sources). The fonts are in `waltkit/assets/fonts/`.
  - `episodes/<episode>/`: `episode.json` (title, film name, join order), `figures.py` and `sources.json` (every number and its source; `walt facts <episode>`), and one folder per part: `part.json`, `script.json`, `scenes.py`.
  - `build/<episode>/<part>/`: what the build makes (`voice.wav`, `cues.json`, `events.json`, `out/`) and `build.json`, the MD5 of every input and output of every phase."""

STEP1_COMMON = """   - **Mac on (mode A, the main copy).** Ask for the folder `~/walt` (`device_request_folder_access`), then run `bash ~/mnt/walt/waltkit/setup.sh` in `device_bash` (packages from `wheels/`, model and fonts checked; a few seconds). Work in `~/mnt/walt` and run everything from there as `./walt …`.
   - Measure the command limit once per chat: a loop of `sleep 5` that writes the elapsed seconds to a file, read after the timeout (180 s so far). Every build gets `WALT_BUDGET=<limit − 10>`.
   - **Mac off (mode B).** Clone `Tihi2806/claude-video-repo`, work in its `walt/` folder and run `./walt setup` (pip, and the model from GitHub). Mode B has not been run end to end yet and MD5 are kept per environment (`reference/cloud.json`): tell the owner before building there. The waltkit branches are not merged into `main` yet: ask which branch."""

# ------------------------------------------------------------------ walt-long
L = open(D + "walt-long.orig.md").read().split("\n")
LONG = [
 {"old_string": "Code: `claude/walt-cartoon/coldopen-v2/coldopen15.py`.", "new_string": "Code: `episodes/paycheck/co/scenes.py` in the waltkit (step 1)."},
 {"old_string": "  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `identity.py`.",
  "new_string": "  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `waltkit/marks.py` (the old `identity.py`)."},
 {"old_string": block(L, 72, 82, "- **Code.** If the `walt-short` skill"),
  "new_string": "- **Code: the waltkit**, one package and one command, `walt` (`claude/waltkit-plan-2026-12-08.md`). On the Mac it is `~/walt`; in the cloud, the `walt/` folder of the GitHub repo `Tihi2806/claude-video-repo`. Code is not kept in the Project.\n" + CODE_COMMON +
                "\n  - `episodes/paycheck/`: the approved episode and the reference, never edited. `co/scenes.py` is the 16:9 cold open, `ch3/scenes.py` the newest chapter pattern, `ch1` and `ch8` the atlas plate, `ch8` the receipt and the counters."},
 {"old_string": block(L, 93, 99, "1. **Workspace.**"),
  "new_string": "1. **Workspace (the waltkit).**\n" + STEP1_COMMON + """
   - **The part's folder.** `./walt new <episode> <part> "<what happens>"` makes `episodes/<episode>/<part>/` (`part.json`, `script.json`, `scenes.py` with the props and `F` imported) and, for a new episode, `episode.json`, `figures.py` and `sources.json`. It never writes over a file, and the skeleton builds as it is. Add the part to `episode.json` "join" yourself.
   - Never copy kit files into a part folder: a part imports `waltkit` (`from waltkit.scene import *`)."""},
 {"old_string": block(L, 115, 115, "5. **Voice.** Run `python3 tts_d.py"),
  "new_string": """5. **Voice.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<part> voice align`.
   - `voice` reads the part's `script.json` and writes `voice.wav` and `cues.est.json` into `build/<episode>/<part>/`; these word times are estimates (±0.2 s; off by more than 1 s in long cues).
   - `align` measures the word starts and writes `cues.json`; the picture is tied to those. A word the recognizer hears wrong gets a replacement pair in `part.json` (`"align": [["walt's", "waltz"]]`, the default of `walt new`).
   - After every change to `script.json`, run it again; the build redoes only what the change reaches."""},
 {"old_string": "The subtitle prints `show`, as `short1.py` does with its `SHOW` table. `coldopen15.py` uses an older `DIGITS` replace list; do not copy that.",
  "new_string": "The subtitle prints `show` (`Film` in `waltkit/film.py`). `episodes/paycheck/co/scenes.py` uses an older `DIGITS` replace list; do not copy that."},
 {"old_string": "   - Take the 16:9 frame from `coldopen15.py`:",
  "new_string": "   - The 16:9 frame is `Film` in `waltkit/film.py` (the skeleton of `walt new` uses it; reference `episodes/paycheck/co/scenes.py`):"},
 {"old_string": "   - Drive Walt with `anim15.Actor`, as `short1.py` does:",
  "new_string": "   - Drive Walt with `Actor` (`waltkit/anim.py`), as `episodes/paycheck/short1/scenes.py` does:"},
 {"old_string": "   - `coldopen15.py` carries an older inline copy of the same engine. Do not copy that part into new chapters; import `anim15`.",
  "new_string": "   - `episodes/paycheck/co/scenes.py` carries an older inline copy of the same engine. Do not copy that part into new chapters; `Actor` comes with `from waltkit.scene import *`."},
 {"old_string": "7. **Test frames.** Check every scene before rendering.",
  "new_string": "7. **Test frames.** Check every scene before rendering: `OUT=<file>.jpg ./walt sheet <episode>/<part> T1 T2 …` (`BLUR=1` for the blurred frame); in mode A stage the file to look at it."},
 {"old_string": block(L, 133, 138, "8. **Build.**"),
  "new_string": """8. **Build.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<part>`, then `./walt check <episode>/<part>`.
   - The build runs voice → align → events → sound → render → concat → mux with the same commands as before and skips a phase whose inputs did not change (`build.json` keeps the MD5 of every input and output). `--dry` says what would run and why.
   - When a phase does not fit the budget, the build stops and names the next command (`--from <phase>`); run it in the next command. Render carries on in steps. On the Mac render takes about 1 s per second of film (9.12.2026: 51–69 s for the 54–82 s chapters, 129 s for chapter 8).
   - `walt check` is one report: the build up to date, word times (words without a time, how far the measurement moved them), loudness (−15 LUFS ±0.5, peak ≤ −1 dBFS), still stretches of 1 s or more, cuts (beats just before a cut, moves and blinks across one), labels (chips and subtitles fit, chips at the same time), figures (every number in `show` and in chips is a figure of `figures.py`; numbers drawn in `scenes.py` are not seen) and frames. Fix every FAIL; read every WARN and "skipped".
   - Still stretches belong only where the tempo wants a hold, after a number or a stamp. Fix in the script any key word that is more than about 0.25 s off.
   - Check the duration and a contact sheet of one frame per second from `build/<episode>/<part>/out/<out>.mp4`."""},
 {"old_string": block(L, 148, 153, "11. **Join (its own session"),
  "new_string": """11. **Join (its own session, when every chapter is approved).** Reference: `claude/walt-cartoon/paycheck-join-notes.md`; code: `waltkit/join.py`.
    - Nothing is rebuilt to prove a part. `./walt verify <episode>` checks every layer of every part on disk against the approved MD5 in `episodes/<episode>/reference/<env>.json`; "all the same" means the approved files are what goes into the film.
    - `./walt approve <episode>/<part> "<the owner's sentence>"` records an approval with the MD5 on disk, but only for a part the reference already holds. A new episode has no reference yet and no `walt` command makes one: tell the owner before the first join. Until then, compare the MD5 in `build.json` with the ones in the part's notes, and `./walt build <episode>/<part> --dry` must say "unchanged" for every phase.
    - A change to a finished part is an edit of its own files (`script.json`, `scenes.py`, `part.json`, `figures.py`, `sources.json`); `walt build` redoes only what the change reaches, and the owner approves the part again. After a change of voice speed or of a spoken figure, read the cuts row of `walt check` and look at a test frame of every changed figure.
    - `./walt join <episode>`: the parts in `episode.json` "join" order → `build/<episode>/final/<out>.mp4`, with `parts.json` (the start of every part) and `join.json` (MD5 and checks). Each part's `out/pic.mp4` and `out/mix.wav`; the 0.12 s cream flash on the first frames of every part after the first, as on every other cut; all other frames copied without re-encoding; the sound encoded once. It checks the frame count, evenly spaced frame times and every copied packet against its part, and stops if one fails.
    - Check by hand: loudness, still stretches, the frames round every join, and every figure against the other chapters (`./walt facts <episode>` lists them; what one chapter says and shows against the rest).
    - Deliver the full file, a 720p copy for the phone and the start time of every chapter; write `claude/walt-cartoon/<episode>-join-notes.md` with the 9-point check for the whole episode."""},
 {"old_string": block(L, 164, 164, "- **A chapter can use an earlier one as a library:**"),
  "new_string": "- **A part can use an earlier one as a library:** paycheck's chapters 2–8 take chapter 1 as `K` (`from episodes.paycheck.shared import ch1 as K`: the strip, the pencil, `wipe`, and the finished plate `K.plate_sheet(c, K.TEND + 1.6)`), with `\"after\": [\"ch1\"]` in `part.json`, so the build takes chapter 1's code and word times as inputs. `episodes/paycheck/ch3/scenes.py` is the newest pattern. For a new episode the plate, the pencil, the receipt and the counter are in `waltkit/props/`."},
 {"old_string": "(`_chunks()` in `ch3.py`)", "new_string": "(`waltkit/film.py`)"},
 {"old_string": "(`paycheck-ch5/ch5.py`, the segments under the stairs)", "new_string": "(`episodes/paycheck/ch5/scenes.py`, the segments under the stairs)"},
 {"old_string": "A move can then start before the one it used to follow, or run into a cut; `paycheck-join/cutscan.py` lists them.",
  "new_string": "A move can then start before the one it used to follow, or run into a cut; `walt check` (cuts) lists those at a cut, and the rest show only in test frames."},
 {"old_string": block(L, 171, 171, "- **A change to a finished chapter** is kept as a patch script") + "\n", "new_string": ""},
]
apply("walt-long", LONG)

# ------------------------------------------------------------------ walt-short
S = open(D + "walt-short.orig.md").read().split("\n")
SHORT = [
 {"old_string": "and its code is in `claude/walt-cartoon/short1/`.", "new_string": "and its code is `episodes/paycheck/short1/` in the waltkit (step 1)."},
 {"old_string": "  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `identity.py`.",
  "new_string": "  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `waltkit/marks.py` (the old `identity.py`)."},
 {"old_string": block(S, 53, 63, "- **Code.** If this skill was saved as a package"),
  "new_string": "- **Code: the waltkit**, one package and one command, `walt` (`claude/waltkit-plan-2026-12-08.md`). On the Mac it is `~/walt`; in the cloud, the `walt/` folder of the GitHub repo `Tihi2806/claude-video-repo`. Code is not kept in the Project.\n" + CODE_COMMON +
                "\n  - `episodes/paycheck/short1/`: the reference Short (9:16: `Film(__file__, layout=\"short\", tail=None)`), never edited."},
 {"old_string": block(S, 74, 80, "1. **Workspace.**"),
  "new_string": "1. **Workspace (the waltkit).**\n" + STEP1_COMMON + """
   - **The Short's folder.** `walt new` makes only 16:9 parts. Copy `episodes/paycheck/short1/` (`part.json`, `script.json`, `scenes.py`) to `episodes/<episode>/<name>/`: the episode it comes from, or its own. Set `part.json` "out" to the new file name.
   - Never copy kit files into the Short's folder: it imports `waltkit` (`from waltkit.scene import *`)."""},
 {"old_string": block(S, 101, 103, "5. **Voice.**"),
  "new_string": """5. **Voice.**
   - The Short's `script.json` with `"speed": 0.95, "gap": 0.25, "lead": 0.3, "tail": 1.7`, and `"gap": 0.45` on cue 0.
   - `WALT_BUDGET=<limit − 10> ./walt build <episode>/<name> voice align`: `voice.wav` and the word times in `build/<episode>/<name>/`. With `"align": null` in `part.json` (as Short #1) they stay estimates (±0.2 s); with a list of replacement pairs (`[["walt's", "waltz"]]`) they are measured.
   - After every change to `script.json`, run it again; the build redoes only what the change reaches."""},
 {"old_string": "   - Copy `short1.py` to `<name>.py` and keep its frame:", "new_string": "   - Start from the copied `scenes.py` (step 1) and keep its frame:"},
 {"old_string": "   - Copy `build-short.sh`, pointing it at `<name>.py` and the new output name.\n", "new_string": ""},
 {"old_string": "with `python3 <name>.py test T1 T2 …` and `full T` for one frame at full size.",
  "new_string": "with `OUT=<file>.jpg ./walt sheet <episode>/<name> T1 T2 …` and `OUT=<file>.png ./walt py episodes.<episode>.<name>.scenes full T` for one frame at full size; in mode A stage the file to look at it."},
 {"old_string": block(S, 124, 129, "8. **Build.**"),
  "new_string": """8. **Build.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<name>`, then `./walt check <episode>/<name>`.
   - The build runs every phase with the same commands as before and skips what did not change; when a phase does not fit the budget it stops and names the next command. Short #1 (33.6 s) renders in about 27 s on the Mac.
   - `walt check` is one report: word times, loudness (−15 LUFS ±0.5, peak ≤ −1 dBFS), still stretches, cuts, figures (every number in `show` and in chips is a figure of the episode's `figures.py`) and frames; labels are skipped in 9:16 (`wrap()` fits its lines itself). Fix every FAIL; read every WARN and "skipped".
   - Motion: the first 8 s have no still stretch. Later, a stretch of 1 s or more is allowed only as a hold on a key number and in the last second.
   - Word times: every word should align. Fix in the script any key word that is more than about 0.25 s off.
   - Check the duration and look at a contact sheet of one frame per second taken from `build/<episode>/<name>/out/<out>.mp4`."""},
]
apply("walt-short", SHORT)
