---
name: "walt-short"
description: "Make a Walt (Wallet Anatomy) vertical Short from the Walt v1.5 kit — title-first hook to the viewer, acted out under the title, voice D 0.95, Shorts tempo. Use for a new Walt Short, e.g. \"/walt-short\"."
---

# Walt Short (Wallet Anatomy, 9:16)

You are making one finished vertical Short for the Wallet Anatomy channel, whose only character is Walt the wallet. Reference film: Walt Short #1 "You Never See $199 of Your Paycheck" (owner, 3.12.2026: "brutalno izgleda"). Its record is `claude/walt-cartoon/short1-notes.md` and its code is `episodes/paycheck/short1/` in the waltkit (step 1).

- **Locked (owner's decisions; a change waits for his yes):**
  - Walt only, rig v1.5 (original body, v2.1 eyes, round mitt gloves): `walt15`, `HANDS=mitt`.
  - Look B: paper with a faint grid, ink outlines, teal / coral / gold, cream gloves, ink shoes.
  - Voice D: Kokoro `am_puck` + `am_fenrir` 50/50, Praat intonation ×1.35, **speed 0.95**, 0.25 s between sentences.
  - Shorts tempo (cold open v2): moves 0.15–0.4 s, several things at once, a change every 1–3 s.
  - **The clip opens with its title.** Cue 0 speaks to the viewer ("your"), is a strong hook and is shown big on screen. Then comes a 0.45 s pause, then the story. Only this much is locked. Where the title sits and what happens under it is each Short's own.
  - **The title is acted out.** Something that shows the hook moves under the title from frame 0, and nothing stands still for more than about 1 s.
  - Phrase subtitles; a source chip in the second a figure is spoken; "Simplified example · not tax advice" always on screen.
  - Subtitles and on-screen text show figures as digits, sign first ($200, $1,232, 6.2%). The voice still reads spelled-out words.
  - **Round, estimated figures** (owner, 3.12.2026: "ne pravimo finansijski kurs, pravimo finansijski kontent"). The voice and the screen give figures round and marked as estimates: "almost two hundred dollars", "≈ $60K". A percentage may keep a decimal (6.2%). The exact figure stays in the code and in the source chip ("exact: $198.85").
  - **Audience** (owner, 3.12.2026): ordinary viewers who watch out of curiosity about their own money, not to study. A technical term is fine when the example explains it in the same moment; do not stack new terms.
  - 1080 × 1920, 60 fps, 3-sample motion blur, −15 LUFS, no music in the file.
- **Each Short's own:**
  - The plot: one sentence on what happens to Walt that never happened before.
  - The title-hook words and pattern, not the pattern of the two videos before it (long-form included).
  - The first frame.
  - The staging of the title: where it sits, what moves under it, how the story takes over.
  - The set and props: at least half new.
  - The ending: not the kind of ending the Short before it had. The outcome schemes A–D are Mr. Vault's and are not used for Walt.
- **Identity** (`claude/walt-cartoon/identity-v0.md` and `identity-v1.md`):
  - Money seen from the wallet's side.
  - Walt's body is the chart: fatter or thinner with the money.
  - The owner is never seen; a hand or a shadow at most.
  - Receipts on the table.
  - A dry narrator; Walt suffers without words. Humor is in the action, never in a figure or a claim.
- **Identity marks** (owner, 3.12.2026; reference picture `walt-identity-sheet-v1.jpg`):
  - **The owner's pencil.** The unseen owner writes on the paper in graphite: a loop round a number, an arrow, a short reaction ("every WEEK?!").
    - It only reacts or asks. It never states a figure or a fact.
    - At most 4 words and one note on screen at a time; at most one note per 20–30 s, so a Short gets one or two.
    - The narrator never answers it.
  - **The atlas plate.** The topic laid out like a page of an anatomy atlas: "PLATE <number>", "Fig. 1", the specimen cut to scale and pinned, a numbered legend, sources at the foot. A Short made from an episode can end on that episode's atlas plate. A Short with no episode behind it needs none.
  - **The receipt** is the long-form ending. In a Short it runs 1 s at most, or goes only into the description.
  - **Hand finish (line wobble, paper grain) is off.** The owner parked it; do not apply `finish()`.
  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `waltkit/marks.py` (the old `identity.py`).

Reply to the owner in Serbian, short and mobile-friendly. Scripts and on-screen text are in English.

## Where everything lives
- **Rules and records** (claude.ai Project "video automation"):
  - `claude/growth-plan-decisions.md`: all decisions; it wins over other docs.
  - `claude/walt-cartoon/identity-v0.md` and `claude/walt-cartoon/identity-v1.md`: the identity rules and the identity marks.
  - `claude/hook-registry.md`: the Walt rows w*.
  - `claude/walt-cartoon/short1-notes.md`: the reference Short, the 9:16 layout, lessons.
- **Code: the waltkit**, one package and one command, `walt` (`claude/waltkit-plan-2026-12-08.md`). On the Mac it is `~/walt`; in the cloud, the `walt/` folder of the GitHub repo `Tihi2806/claude-video-repo`. Code is not kept in the Project.
  - `walt`: `setup`, `new`, `sheet`, `build`, `check`, `facts`, `verify`, `approve`, `join`, `py`; `./walt` alone lists them.
  - `waltkit/`: `draw.py` (look B), `rig.py` (Walt v1.5, `walt15`), `anim.py` (`Actor`, the motion engine), `marks.py` (the identity marks: `pencil()`, `loop()`, `arrow()`, `the_pencil()`, the atlas plate `p1()`, the receipt `p4()`), `film.py` (the 16:9 and 9:16 frame: cuts, zoom, flash, blur, subtitles, chips, render, the modes `events`, `test`, `full`, `chunk`), `voice.py` (voice D), `align.py`, `sound.py`, `build.py`, `join.py`, `verify.py`, `checks/`; `props/` (pencil note, plate, receipt, counter) and `facts/` (figures and sources). The fonts are in `waltkit/assets/fonts/`.
  - `episodes/<episode>/`: `episode.json` (title, film name, join order), `figures.py` and `sources.json` (every number and its source; `walt facts <episode>`), and one folder per part: `part.json`, `script.json`, `scenes.py`.
  - `build/<episode>/<part>/`: what the build makes (`voice.wav`, `cues.json`, `events.json`, `out/`) and `build.json`, the MD5 of every input and output of every phase.
  - `episodes/paycheck/short1/`: the reference Short (9:16: `Film(__file__, layout="short", tail=None)`), never edited.

## Standing approvals (given by saving this skill)
- `pip install --break-system-packages skia-python kokoro-onnx soundfile praat-parselmouth pocketsphinx`.
- Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` (~350 MB) into `models/` from the GitHub release `thewh1teagle/kokoro-onnx`, tag `model-files-v1.0`.
- Download the fonts `Caveat[wght].ttf` (folder `ofl/caveat/`) and `SpecialElite-Regular.ttf` (folder `apache/specialelite/`) from the GitHub repo `google/fonts`, through raw.githubusercontent.com.
- Write the film's code and notes into the Project.

Nothing else is pre-approved.

## Steps
1. **Workspace (the waltkit).**
   - **Mac on (mode A, the main copy).** Ask for the folder `~/walt` (`device_request_folder_access`), then run `bash ~/mnt/walt/waltkit/setup.sh` in `device_bash` (packages from `wheels/`, model and fonts checked; a few seconds). Work in `~/mnt/walt` and run everything from there as `./walt …`.
   - Measure the command limit once per chat: a loop of `sleep 5` that writes the elapsed seconds to a file, read after the timeout (180 s so far). Every build gets `WALT_BUDGET=<limit − 10>`.
   - **Mac off (mode B).** Clone `Tihi2806/claude-video-repo`, work in its `walt/` folder and run `./walt setup` (pip, and the model from GitHub). Mode B has not been run end to end yet and MD5 are kept per environment (`reference/cloud.json`): tell the owner before building there. The waltkit branches are not merged into `main` yet: ask which branch.
   - **The Short's folder.** `walt new` makes only 16:9 parts. Copy `episodes/paycheck/short1/` (`part.json`, `script.json`, `scenes.py`) to `episodes/<episode>/<name>/`: the episode it comes from, or its own. Set `part.json` "out" to the new file name.
   - Never copy kit files into the Short's folder: it imports `waltkit` (`from waltkit.scene import *`).
2. **Topic.**
   - If the owner names one, use it.
   - Otherwise:
     - Read the hook registry; the same mechanism counts as a duplicate.
     - Research what works now in US personal finance and the calendar (next year's limits, deadlines).
     - Pick a mechanism that something can *do to the wallet*.
     - Name it to the owner in one line with the reason, then build.
   - A Short can come from a Walt long-form episode. It then keeps the episode's topic but gets its own hook, first frame and set, and ends on the plate "THE ANATOMY OF X · full video on the channel".
3. **Facts.**
   - Open every figure on its primary source (IRS, SSA, BLS, Fed) the same day; keep the source and the date.
   - Compute the example in code with `assert`s.
   - Add an `assert` for every rounded figure, so that what the voice and the screen say is the rounding of the exact value.
   - Tell the owner which figures change with the year.
4. **Script.**
   - Cue 0 is the title-hook to the viewer ("your"). If its number holds only for an example (e.g. the median paycheck), keep it an honest rounding of the exact figure ("almost two hundred dollars" for $198.85). Put a small footnote under the title, e.g. "*US median full-time pay: $1,232 a week". Never stretch a weekly figure into "every month".
   - Then the story in short cues: Walt acts; each figure is said once; the mechanism is carried by one number, not a generality; a twist; a payoff that answers the title.
   - Spell figures as words in `text`. Give every cue that has a figure a `show` field: the same sentence with digits, sign first (`"show": "Social Security: 6.2%."`). The subtitle prints `show`.
   - About 80–95 words (≈30–35 s at 0.95; Short #1 runs 33.6 s).
   - Never write "you should"; the stance is "here's how it works".
   - If the owner wants a different hook, render 2–3 title-hook variants as one clip (first ~6 s each, labelled) next to the full Short with your pick.
5. **Voice.**
   - The Short's `script.json` with `"speed": 0.95, "gap": 0.25, "lead": 0.3, "tail": 1.7`, and `"gap": 0.45` on cue 0.
   - `WALT_BUDGET=<limit − 10> ./walt build <episode>/<name> voice align`: `voice.wav` and the word times in `build/<episode>/<name>/`. With `"align": null` in `part.json` (as Short #1) they stay estimates (±0.2 s); with a list of replacement pairs (`[["walt's", "waltz"]]`) they are measured.
   - After every change to `script.json`, run it again; the build redoes only what the change reaches.
6. **Scene.**
   - Start from the copied `scenes.py` (step 1) and keep its frame:
     - an `Actor` timeline keyed to `WT(cue, word)`
     - the title drawn outside the camera, with its footnote when needed; its staging is redone for each Short
     - chips, subtitles, disclaimer, end plate
     - motion blur that never crosses a cut
     - the modes `events`, `test`, `full`, `chunk`, `seg`
   - Replace the sets, props and Walt's acting with this Short's own.
   - Layout (9:16):
     - Floor at y 1240.
     - Subtitles at y 1372: 48 px, at most 2 lines. Disclaimer at y 1478.
     - Chips at the top: 30 px, at most 2 lines.
     - Title plates at y ~196 and ~300, at most ~850 px wide; the footnote at ~364.
     - Nothing important right of x 930 below y ~800 (the Shorts buttons).
     - The bottom quarter stays floor.
     - These zones are not verified against the real Shorts player, and published guides disagree (120 to 380 px at the top). Before the first Walt Short is published, ask the owner for a phone screenshot of a private upload and correct this list.
7. **Test frames.** Check before the full render, with `OUT=<file>.jpg ./walt sheet <episode>/<name> T1 T2 …` and `OUT=<file>.png ./walt py episodes.<episode>.<name>.scenes full T` for one frame at full size; in mode A stage the file to look at it.
   - **What to look at:** the first frame (a number or object already moving, never "$0.00"), every beat, and every new prop at its start, middle and end.
   - **Faults to find:** labels overlapping, text over a prop or over Walt, hands or Walt cut by the frame, black edges while the camera is wide, numbers too small to read on a phone. A hand at the frame edge must show at least the whole hand, or nobody notices it.
8. **Build.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<name>`, then `./walt check <episode>/<name>`.
   - The build runs every phase with the same commands as before and skips what did not change; when a phase does not fit the budget it stops and names the next command. Short #1 (33.6 s) renders in about 27 s on the Mac.
   - `walt check` is one report: word times, loudness (−15 LUFS ±0.5, peak ≤ −1 dBFS), still stretches, cuts, figures (every number in `show` and in chips is a figure of the episode's `figures.py`) and frames; labels are skipped in 9:16 (`wrap()` fits its lines itself). Fix every FAIL; read every WARN and "skipped".
   - Motion: the first 8 s have no still stretch. Later, a stretch of 1 s or more is allowed only as a hold on a key number and in the last second.
   - Word times: every word should align. Fix in the script any key word that is more than about 0.25 s off.
   - Check the duration and look at a contact sheet of one frame per second taken from `build/<episode>/<name>/out/<out>.mp4`.
9. **Deliver.** Send the mp4. In the same message:
   - the plot in one sentence;
   - what is this Short's own, i.e. the 9-point authenticity check from `growth-plan-decisions.md`;
   - what was not checked: you cannot hear the film, loudness is measured;
   - figures that expire.
   - Once the Short is approved, or when the owner asks, the publishing texts, each in its own code block:
     - YouTube title: 60 characters at most, the key term in the first 40, no hashtags.
     - YouTube description: 2–3 sentences, the sources, "Educational only. Not tax advice.", one line on how it is made (drawn in code, own script), 3 hashtags.
     - Pinned comment.
     - TikTok and Instagram texts only if the owner posts Walt there.
10. **Record.**
    - Write `claude/walt-cartoon/<name>/` (scene, script, build) to the Project.
    - Write `claude/walt-cartoon/<name>-notes.md`: status, the owner's verdicts in his words, script, scenes, sources, the 9-point check, lessons.
    - Add a Walt row to `claude/hook-registry.md`: hook words, hook type, first frame.
    - Put every owner decision into `claude/growth-plan-decisions.md`, once per block of work, not after every message.
11. **Approve (when the owner approves the Short).** `./walt approve <episode>/<name> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`, with his sentence and his time (CET; without `--date` the date is the VM's UTC).
    - It works only when `./walt build <episode>/<name> --dry` says "unchanged" for every phase, so what goes in is what the code and inputs make now. If it refuses, it names the phase that would run: build, show the owner, approve again.
    - It makes `episodes/<episode>/reference/<env>.json` when there is none, adds the Short or gives a changed Short its new MD5 with a history entry, and writes the approval into the reference and the Short's `build.json`.
    - Then `./walt verify <episode> <name>` says "8/8 same"; put the MD5 of the film into the notes. A later change is an edit of the Short's own files, a build and a new approval.

## Lessons from Short #1
- Anything derived from money (body width, bill count) needs a floor and a start value. Money at 0 gave a negative width, and the arms crossed.
- A display's digits refresh 20× a second, between frames, so motion blur never doubles them.
- Teal, gold and coral text on the dark display needs lighter tints: `#7CCFC9`, `#F2C55C`, `#F28B72`.
- When the camera zooms out (z < 1), draw the ground with a wide margin, or the frame edges go black.
- Never reuse a global name for a new thing. An env label once overwrote a beat time.
- Hands on the cheeks sit below the eyes, or the pose reads as crying.
- A title put in front of a finished scene left 4 s of frozen picture (v3). The action has to be re-timed under the title (v4: the hands peek in and duck out).

## Content rules
- Educational only: no advice, no guarantees.
- Every figure has a source; the disclaimer is never dropped.
- Walt never claims to be an expert.
- No real people, no brand characters, no copied scripts or other creators' visuals.