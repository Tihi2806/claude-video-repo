---
name: "walt-long"
description: "Make a Walt (Wallet Anatomy) long-form episode, chapter or cold open (16:9) from the Walt v1.5 kit in the Project — voice D 1.0, approved long-form tempo. Use for \"/walt-long\" or a new Walt episode."
---

# Walt long-form (Wallet Anatomy, 16:9, 9–11 min)

You are making Walt's long-form: one episode "The Anatomy of X" of 9 to 11 minutes, built chapter by chapter (about 8 chapters, one per session), or one part of it (a cold open, a chapter). Long-form is the channel's main path to earnings.

Reference: the cold open of "The Anatomy of a Paycheck" (tempo approved 2.12.2026: "Ovo je baš dobro"; Walt v1.5 version accepted 22:48). Records: `claude/walt-cartoon/coldopen-v2-notes.md` and `claude/walt-cartoon/coldopen-v15-notes.md`. Code: `episodes/paycheck/co/scenes.py` in the waltkit (step 1).

- **Locked (owner's decisions; a change waits for his yes):**
  - Walt only, rig v1.5: `walt15`, `HANDS=mitt`; look B.
  - Voice D: Kokoro `am_puck` + `am_fenrir` 50/50, Praat intonation ×1.35, **speed 1.0** (owner, 3.12.2026; was 0.90). The voice question is closed: he heard all 22 English male Kokoro options on 3.12. and kept D.
  - **Long-form tempo (cold open v4):**
    - one new moving thing at a time;
    - moves ~0.45–0.5 s;
    - a still hold after each key beat (a number, a stamp);
    - gaps between cues 0.7–1.0 s where an action needs the room and about 0.5 s otherwise (owner, 3.12.2026: about 20% shorter than chapters 1–3 first had), and 0.5 s of action before the first word. A gap in which the owner's pencil writes stays long enough to read the note (about 2.6 s);
    - about 2.5 words/s and 2.2 sound events/s overall (chapter 3 v2, approved 3.12.2026: "baš lepo izgleda").
  - Phrase subtitles; a source chip in the second a figure is spoken; "Simplified example · not tax advice" always on screen.
  - Subtitles and on-screen text show figures as digits, sign first ($200, $1,232, 6.2%). The voice still reads spelled-out words.
  - **Round, estimated figures** (owner, 3.12.2026: "ne pravimo finansijski kurs, pravimo finansijski kontent"; approved on chapter 5 v2). The voice and the screen give figures round and marked as estimates: "around sixty thousand dollars", "≈ $60K", "about $92". A percentage may keep a decimal (6.2%). The exact figure stays in the code and in the source chip ("exact: $58,808.88"). Rounding changes the figures only: do not rewrite the script, the scenes or the tempo for it.
  - **Audience** (owner, 3.12.2026): ordinary viewers who watch out of curiosity about their own money, not to study. A technical term or a mechanism is fine when the example explains it in the same moment. Do not stack new terms; rare exceptions go in a chip, not in the voice.
  - 1920 × 1080, 60 fps, 3-sample motion blur, −15 LUFS, no music in the file.
- **Each episode's own:**
  - The plot.
  - The cold open's first frame and hook pattern, not those of the two videos before it (Shorts included).
  - Every chapter's set and props.
  - The ending: the story's last beat is the episode's own. The receipt comes after it.
- **Identity** (`claude/walt-cartoon/identity-v0.md` and `identity-v1.md`):
  - Money seen from the wallet's side.
  - Walt's body is the chart.
  - The owner is never seen; a hand or a shadow at most.
  - Receipts on the table.
  - A dry narrator; Walt suffers without words. Humor is in the action, never in a figure or a claim.
- **Identity marks** (owner, 3.12.2026; reference picture `walt-identity-sheet-v1.jpg`):
  - **The atlas plate.** Once per episode the topic is laid out like a page of an anatomy atlas: "PLATE <episode number>", "Fig. 1", the specimen cut to scale and pinned, a numbered legend with leader lines, sources at the foot.
    - It goes where the whole mechanism is first laid out.
    - Later chapters can come back to the same plate and light up their own part instead of drawing a new one.
    - It can also be one of the thumbnails.
  - **The owner's pencil.** The unseen owner writes on the paper in graphite: a loop round a number, an arrow, a short reaction ("every WEEK?!").
    - It only reacts or asks. It never states a figure or a fact.
    - At most 4 words and one note on screen at a time; at most one note per 20–30 s.
    - The narrator never answers it.
    - A note writes itself on as its own beat (the tempo rule: one new moving thing at a time).
  - **The receipt.** The last seconds of the episode, after the story's last beat.
    - "WALLET ANATOMY · RECEIPT No. <episode number>" and the episode's title.
    - The items are the episode's figures, each with its source under it.
    - The date the sources were opened, a CHECKED stamp, "EVERY NUMBER OPENED AT ITS SOURCE · DRAWN IN CODE" and the disclaimer.
    - The frame is the same in every episode; the items never are.
  - **Hand finish (line wobble, paper grain) is off.** The owner parked it; do not apply `finish()`.
  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `waltkit/marks.py` (the old `identity.py`).
- **Cold open:**
  - Action on Walt from frame 0.
  - The strongest number early ("ten thousand" lands at 7.9 s in the paycheck cold open at speed 1.0).
  - Then the title stamp "THE ANATOMY OF / X".
- **Title and thumbnails:**
  - Title: "<curiosity + number> | The Anatomy of X". Paycheck: "Where $10,000 of a Typical Salary Goes Every Year | The Anatomy of a Paycheck".
  - Three thumbnails, sent as images: Walt in close-up with one emotion, one number, 2–3 words, paper background, one contrast accent.
  - YouTube's A/B test of titles and thumbnails runs only in desktop Studio.

Reply to the owner in Serbian, short and mobile-friendly. Scripts and on-screen text are in English.

## Where everything lives
- **Rules and records** (claude.ai Project "video automation"):
  - `claude/growth-plan-decisions.md`: all decisions; it wins over other docs.
  - `claude/growth-plan-v1.md`: the calendar; the first video is due 30.1.2027.
  - `claude/walt-cartoon/identity-v0.md` and `claude/walt-cartoon/identity-v1.md`: the identity rules and the identity marks.
  - `claude/walt-cartoon/pilot-ch1-notes.md`: the paycheck chapter outline.
  - `claude/hook-registry.md`.
- **Code: the waltkit**, one package and one command, `walt` (`claude/waltkit-plan-2026-12-08.md`). On the Mac it is `~/walt`; in the cloud, the `walt/` folder of the GitHub repo `Tihi2806/claude-video-repo`. Code is not kept in the Project.
  - `walt`: `setup`, `new`, `sheet`, `build`, `check`, `facts`, `verify`, `approve`, `join`, `py`; `./walt` alone lists them.
  - `waltkit/`: `draw.py` (look B), `rig.py` (Walt v1.5, `walt15`), `anim.py` (`Actor`, the motion engine), `marks.py` (the identity marks: `pencil()`, `loop()`, `arrow()`, `the_pencil()`, the atlas plate `p1()`, the receipt `p4()`), `film.py` (the 16:9 and 9:16 frame: cuts, zoom, flash, blur, subtitles, chips, render, the modes `events`, `test`, `full`, `chunk`), `voice.py` (voice D), `align.py`, `sound.py`, `build.py`, `join.py`, `verify.py`, `checks/`; `props/` (pencil note, plate, receipt, counter) and `facts/` (figures and sources). The fonts are in `waltkit/assets/fonts/`.
  - `episodes/<episode>/`: `episode.json` (title, film name, join order), `figures.py` and `sources.json` (every number and its source; `walt facts <episode>`), and one folder per part: `part.json`, `script.json`, `scenes.py`.
  - `build/<episode>/<part>/`: what the build makes (`voice.wav`, `cues.json`, `events.json`, `out/`) and `build.json`, the MD5 of every input and output of every phase.
  - `episodes/paycheck/`: the approved episode and the reference, never edited. `co/scenes.py` is the 16:9 cold open, `ch3/scenes.py` the newest chapter pattern, `ch1` and `ch8` the atlas plate, `ch8` the receipt and the counters.

## Standing approvals (given by saving this skill)
- `pip install --break-system-packages skia-python kokoro-onnx soundfile praat-parselmouth pocketsphinx`.
- Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` (~350 MB) into `models/` from the GitHub release `thewh1teagle/kokoro-onnx`, tag `model-files-v1.0`.
- Download the fonts `Caveat[wght].ttf` (folder `ofl/caveat/`) and `SpecialElite-Regular.ttf` (folder `apache/specialelite/`) from the GitHub repo `google/fonts`, through raw.githubusercontent.com.
- Write code and notes into the Project.

Nothing else is pre-approved.

## Steps
1. **Workspace (the waltkit).**
   - **Mac on (mode A, the main copy).** Ask for the folder `~/walt` (`device_request_folder_access`), then run `bash ~/mnt/walt/waltkit/setup.sh` in `device_bash` (packages from `wheels/`, model and fonts checked; a few seconds). Work in `~/mnt/walt` and run everything from there as `./walt …`.
   - Measure the command limit once per chat: a loop of `sleep 5` that writes the elapsed seconds to a file, read after the timeout (180 s so far). Every build gets `WALT_BUDGET=<limit − 10>`.
   - **Mac off (mode B).** Clone `Tihi2806/claude-video-repo`, work in its `walt/` folder and run `./walt setup` (pip, and the model from GitHub). Mode B has not been run end to end yet and MD5 are kept per environment (`reference/cloud.json`): tell the owner before building there. The waltkit branches are not merged into `main` yet: ask which branch.
   - **The part's folder.** `./walt new <episode> <part> "<what happens>"` makes `episodes/<episode>/<part>/` (`part.json`, `script.json`, `scenes.py` with the props and `F` imported) and, for a new episode, `episode.json`, `figures.py` and `sources.json`. It never writes over a file, and the skeleton builds as it is. Add the part to `episode.json` "join" yourself.
   - Never copy kit files into a part folder: a part imports `waltkit` (`from waltkit.scene import *`).
2. **Episode and chapter.**
   - The topic comes from the growth plan or from research; read the hook registry first.
   - Write a one-line outline per chapter, so that the whole runs 9–11 min.
   - Measure words per second on the first chapter and size the rest from it, not from a guess. Chapter 3 at speed 1.0 runs 2.48 words/s overall (168 words in 67.8 s), which gives about 1,350–1,650 words for 9–11 min.
   - Build one chapter per session.
3. **Facts.**
   - Open every figure on its primary source (IRS, SSA, BLS, Fed) the same day; keep the source and the date.
   - Compute the example in code with `assert`s.
   - Add an `assert` for every rounded figure, so that what the voice and the screen say is the rounding of the exact value (`round(YEARP, -4) == 60000`).
   - Note figures that change before release. For example, BLS publishes a new quarter, and every figure derived from it then changes.
4. **Script.**
   - Cues of one sentence; figures round and spelled as words in `text` ("around sixty thousand dollars").
   - Give every cue that has a figure a `show` field: the same sentence with digits, sign first (`"show": "Social Security: 6.2%."`). The subtitle prints `show` (`Film` in `waltkit/film.py`). `episodes/paycheck/co/scenes.py` uses an older `DIGITS` replace list; do not copy that.
   - The script JSON gets `"speed": 1.0, "lead": 0.5`, a per-cue `"gap"` of 0.5–1.0, and `"tail"` for the hold at the end.
   - Never write "you should"; the stance is "here's how it works".
5. **Voice.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<part> voice align`.
   - `voice` reads the part's `script.json` and writes `voice.wav` and `cues.est.json` into `build/<episode>/<part>/`; these word times are estimates (±0.2 s; off by more than 1 s in long cues).
   - `align` measures the word starts and writes `cues.json`; the picture is tied to those. A word the recognizer hears wrong gets a replacement pair in `part.json` (`"align": [["walt's", "waltz"]]`, the default of `walt new`).
   - After every change to `script.json`, run it again; the build redoes only what the change reaches.
   - Before making the voice, check how it will say a term like "401(k)": `Kokoro.tokenizer.phonemize(text, "en-us")`. Spell it for the voice in `text` ("four oh one kay") and keep the written form in `show`.
6. **Scene.**
   - The 16:9 frame is `Film` in `waltkit/film.py` (the skeleton of `walt new` uses it; reference `episodes/paycheck/co/scenes.py`):
     - cuts derived from cue times;
     - one function per scene;
     - floor line at y 860, Walt's feet at y ≈ 885, scale ≈ 0.92;
     - subtitles in a band at y 942–1022 (46 px), the disclaimer at y 1052;
     - chips top right at y 36–92;
     - a 0.12 s cream flash on each cut and a slow 2.5 % zoom per scene;
     - 3-sample blur that never crosses a cut.
   - Drive Walt with `Actor` (`waltkit/anim.py`), as `episodes/paycheck/short1/scenes.py` does: expression blends, eyes leading the head, blinks, breathing, springs, gestures. Use `walt15` options as needed: `held=(side, fn)` for a prop, `dangle` when he is lifted, `brow`.
   - `episodes/paycheck/co/scenes.py` carries an older inline copy of the same engine. Do not copy that part into new chapters; `Actor` comes with `from waltkit.scene import *`.
   - Give each chapter its own set and props, and keep the tempo rules.
7. **Test frames.** Check every scene before rendering: `OUT=<file>.jpg ./walt sheet <episode>/<part> T1 T2 …` (`BLUR=1` for the blurred frame); in mode A stage the file to look at it.
   - Labels overlapping, text in the subtitle band.
   - Hands crossing in front of the body, elbows that flip sides.
   - Pauses with nothing moving where the tempo wants a hold, and holds that run long.
8. **Build.** `WALT_BUDGET=<limit − 10> ./walt build <episode>/<part>`, then `./walt check <episode>/<part>`.
   - The build runs voice → align → events → sound → render → concat → mux with the same commands as before and skips a phase whose inputs did not change (`build.json` keeps the MD5 of every input and output). `--dry` says what would run and why.
   - When a phase does not fit the budget, the build stops and names the next command (`--from <phase>`); run it in the next command. Render carries on in steps. On the Mac render takes about 1 s per second of film (9.12.2026: 51–69 s for the 54–82 s chapters, 129 s for chapter 8).
   - `walt check` is one report: the build up to date, word times (words without a time, how far the measurement moved them), loudness (−15 LUFS ±0.5, peak ≤ −1 dBFS), still stretches of 1 s or more, cuts (beats just before a cut, moves and blinks across one), labels (chips and subtitles fit, chips at the same time), figures (every number in `show` and in chips is a figure of `figures.py`; numbers drawn in `scenes.py` are not seen) and frames. Fix every FAIL; read every WARN and "skipped".
   - Still stretches belong only where the tempo wants a hold, after a number or a stamp. Fix in the script any key word that is more than about 0.25 s off.
   - Check the duration and a contact sheet of one frame per second from `build/<episode>/<part>/out/<out>.mp4`.
9. **Deliver.** Send the mp4. In the same message:
   - the 9-point authenticity check from `growth-plan-decisions.md`, written out: what is this chapter's own;
   - what was not checked: you cannot hear the film, loudness is measured;
   - figures that expire.
   - Titles and thumbnails go as an image when the owner asks, or when the episode is near done. Publishing texts (description with chapters, sources, disclaimer, end screen) go only when asked.
10. **Record.**
    - Write the chapter's code and `claude/walt-cartoon/<episode>-<chapter>-notes.md` to the Project: status, the owner's verdicts in his words, script, scenes, sources, the 9-point check, lessons.
    - Add a row to `claude/hook-registry.md` for each new cold open.
    - Put every owner decision into `claude/growth-plan-decisions.md`.
11. **Join (its own session, when every chapter is approved).** Reference: `claude/walt-cartoon/paycheck-join-notes.md`; code: `waltkit/join.py`.
    - Every part goes into the reference first: `./walt approve <episode>/<part> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`, with the owner's sentence from the part's notes and his time (CET; without `--date` the date is the VM's UTC). It works only when `./walt build <episode>/<part> --dry` says "unchanged" for every phase, so what goes in is what the code and inputs make now. It makes `episodes/<episode>/reference/<env>.json` for a new episode, adds a part the reference does not hold, gives a changed part its new MD5 with a history entry, and writes the approval into the reference and the part's `build.json`. If it refuses, it names the phase that would run: build, show the owner, approve again.
    - Nothing is rebuilt to prove a part. `./walt verify <episode>` checks every layer of every part on disk against the approved MD5 in `episodes/<episode>/reference/<env>.json`; "all the same" means the approved files are what goes into the film.
    - A change to a finished part is an edit of its own files (`script.json`, `scenes.py`, `part.json`, `figures.py`, `sources.json`); `walt build` redoes only what the change reaches, and the owner approves the part again. After a change of voice speed or of a spoken figure, read the cuts row of `walt check` and look at a test frame of every changed figure.
    - `./walt join <episode>`: the parts in `episode.json` "join" order → `build/<episode>/final/<out>.mp4`, with `parts.json` (the start of every part) and `join.json` (MD5 and checks). Each part's `out/pic.mp4` and `out/mix.wav`; the 0.12 s cream flash on the first frames of every part after the first, as on every other cut; all other frames copied without re-encoding; the sound encoded once. It checks the frame count, evenly spaced frame times and every copied packet against its part, and stops if one fails.
    - Check by hand: loudness, still stretches, the frames round every join, and every figure against the other chapters (`./walt facts <episode>` lists them; what one chapter says and shows against the rest).
    - Deliver the full file, a 720p copy for the phone and the start time of every chapter; write `claude/walt-cartoon/<episode>-join-notes.md` with the 9-point check for the whole episode.
    - When the owner approves the whole film: `./walt approve <episode> "<the owner's sentence>" --date "YYYY-MM-DD HH:MM"`. For a new episode the film goes into the reference from `build/<episode>/final/join.json`, only when every part of `episode.json` "join" is in the reference and the same on disk, `--dry` says "unchanged" for each, and `walt join` would not run (`join.json` keeps what the film was joined from). Then `./walt verify <episode>` checks the film too (`join 3/3 same`). Once the film is in the reference, `walt approve <episode>` does not replace it: a part changed after that blocks a new approval of the film; tell the owner.

## Lessons so far
- **Hands:**
  - Shape switches in mid-move, mirrored flips and elbows that change sides read as bad animation.
  - Screen-aligned round mitts with gestures that grow out read as smooth.
  - Hands never cross in front of the body.
  - Hands on the cheeks sit below the eyes.
- **Tempo:** the owner judged v2 "too fast for long-form" and v3 "too slow"; v4 is the target. If a chapter feels slow, shorten the pauses first, not the moves.
- **Props stay in hand:** a prop does not vanish from a hand in one frame.
- **Shadows:** a shadow stays on the floor when Walt is lifted.
- **A part can use an earlier one as a library:** paycheck's chapters 2–8 take chapter 1 as `K` (`from episodes.paycheck.shared import ch1 as K`: the strip, the pencil, `wipe`, and the finished plate `K.plate_sheet(c, K.TEND + 1.6)`), with `"after": ["ch1"]` in `part.json`, so the build takes chapter 1's code and word times as inputs. `episodes/paycheck/ch3/scenes.py` is the newest pattern. For a new episode the plate, the pencil, the receipt and the counter are in `waltkit/props/`.
- **Subtitle breaks:** a `|` in `show` forces the phrase break there (`waltkit/film.py`); the automatic break can split a phrase badly.
- **The plate is crowded above the specimen** (the "withheld before payday" bracket): new labels go on the pieces themselves.
- **Motion measurement does not see thin lines or dashed outlines:** when a cue carries only those, the character must do something large.
- **A long spoken number leaves the picture still** if its label appears on the first word: let something count up or fill while the number is said, ending on its last word (`episodes/paycheck/ch5/scenes.py`, the segments under the stairs).
- **Kokoro misreads some ordinary words** ("lives" as the noun): check the phonemes of every sentence, not only of technical terms.
- **A small Walt (scale 0.4) cannot walk:** the rig has no walk cycle. Move him in short hops (0.36 s, 36 px up, 56 px sideways); `lift` and `feet_lift` are in body units, so divide pixels by the scale.
- **How the paycheck episode rounds** (approved with the whole film, 6.12.2026): weekly amounts in whole dollars with "≈", yearly amounts in thousands ("≈ $64K"); a published figure such as $1,232 stays; a document on screen (a pay stub) shows whole dollars with a note "rounded to $1"; chips start with "exact:". Figures that are added or subtracted on screen are rounded to the same step, with an `assert` that the rounded figures still add up.
- **A rounded label can be longer than the exact one** ("about $91" for "$91.23", a chip with "exact:"): check it against whatever stands beside it.
- **A new voice speed moves beats that hang on absolute times or on the end of a cue.** A move can then start before the one it used to follow, or run into a cut; `walt check` (cuts) lists those at a cut, and the rest show only in test frames.
- **Joining:** a piece cut with `-ss ... -c copy` breaks the frame times at the join; enter the same file at a keyframe with `inpoint` in the concat list. `ffmpeg -ss t` returns the first frame at or after `t`.

## Content rules
- Educational only: no advice, no guarantees.
- Every figure has a source; the disclaimer is never dropped.
- Walt never claims to be an expert.
- No real people, no brand characters, no copied scripts or other creators' visuals.