---
name: "walt-long"
description: "Make a Walt (Wallet Anatomy) long-form episode, chapter or cold open (16:9) from the Walt v1.5 kit in the Project — voice D 1.0, approved long-form tempo. Use for \"/walt-long\" or a new Walt episode."
---

# Walt long-form (Wallet Anatomy, 16:9, 9–11 min)

You are making Walt's long-form: one episode "The Anatomy of X" of 9 to 11 minutes, built chapter by chapter (about 8 chapters, one per session), or one part of it (a cold open, a chapter). Long-form is the channel's main path to earnings.

Reference: the cold open of "The Anatomy of a Paycheck" (tempo approved 2.12.2026: "Ovo je baš dobro"; Walt v1.5 version accepted 22:48). Records: `claude/walt-cartoon/coldopen-v2-notes.md` and `claude/walt-cartoon/coldopen-v15-notes.md`. Code: `claude/walt-cartoon/coldopen-v2/coldopen15.py`.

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
  - In the code, `plate()` is the small label pill. The atlas plate is `p1()` in `identity.py`.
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
- **Code.** If the `walt-short` skill was saved as a package, the kit is its folder `kit/` (the `walt-short` folder sits next to this skill's folder): all the files below under their own names, plus `motion_scan.py` and `align_check.py`. Otherwise the same files are in the Project at these paths:
  - `claude/walt-cartoon/coldopen-v2/waltlib.py`
  - `claude/walt-cartoon/rig-v2/walt2.py`
  - `claude/walt-cartoon/rig-v15/walt15.py`
  - `claude/walt-cartoon/short1/anim15.py`: `Actor`, the motion engine.
  - `claude/walt-cartoon/coldopen-v2/tts_d.py`
  - `claude/walt-cartoon/rig-v2/sound.py`
  - `claude/walt-cartoon/coldopen-v2/coldopen15.py`: the 16:9 reference.
  - `claude/walt-cartoon/coldopen-v2/build15.sh`
  - `claude/walt-cartoon/coldopen-v2/script-long.json`
  - `claude/walt-cartoon/identity/identity.py`: the identity marks. `pencil()`, `loop()`, `arrow()` and `the_pencil()` draw the owner's pencil; `p1()` is the atlas plate; `p4()` is the receipt. It needs the fonts from step 1.

## Standing approvals (given by saving this skill)
- `pip install --break-system-packages skia-python kokoro-onnx soundfile praat-parselmouth pocketsphinx`.
- Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` (~350 MB) into `models/` from the GitHub release `thewh1teagle/kokoro-onnx`, tag `model-files-v1.0`.
- Download the fonts `Caveat[wght].ttf` (folder `ofl/caveat/`) and `SpecialElite-Regular.ttf` (folder `apache/specialelite/`) from the GitHub repo `google/fonts`, through raw.githubusercontent.com.
- Write code and notes into the Project.

Nothing else is pre-approved.

## Steps
1. **Workspace.**
   - If `../walt-short/kit/` exists, `cp` its files into one work folder.
   - If it does not, look for the folder `/mnt/project/`. It exists in a chat with the Project attached and holds every Project doc as a file, with `/` in the path replaced by `_` (e.g. `claude_walt-cartoon_rig-v15_walt15.py`). `cp` the code files from there under their own names.
   - Only if neither exists: copy the code files above from the Project into one folder, byte for byte (`project_read`, then write them unchanged). Tell the owner that this costs tokens in every new chat.
   - Install the packages and download the model.
   - Check the font: `/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf`.
   - For the identity marks, download Caveat (pencil) and Special Elite (receipt, amounts on the atlas plate) into `fonts/`. Lora (atlas plate) is at `/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf` and `Lora-Italic-Variable.ttf`.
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
   - Give every cue that has a figure a `show` field: the same sentence with digits, sign first (`"show": "Social Security: 6.2%."`). The subtitle prints `show`, as `short1.py` does with its `SHOW` table. `coldopen15.py` uses an older `DIGITS` replace list; do not copy that.
   - The script JSON gets `"speed": 1.0, "lead": 0.5`, a per-cue `"gap"` of 0.5–1.0, and `"tail"` for the hold at the end.
   - Never write "you should"; the stance is "here's how it works".
5. **Voice.** Run `python3 tts_d.py script-<chapter>.json`. It writes `voice.wav` and `cues.json`; word times are estimates (±0.2 s; off by more than 1 s in long cues). Then run `python3 align_fix.py` (`claude/walt-cartoon/paycheck-ch1/align_fix.py`): it replaces the estimates in `cues.json` with measured word starts, and the picture is tied to those.
   - Before making the voice, check how it will say a term like "401(k)": `Kokoro.tokenizer.phonemize(text, "en-us")`. Spell it for the voice in `text` ("four oh one kay") and keep the written form in `show`.
6. **Scene.**
   - Take the 16:9 frame from `coldopen15.py`:
     - cuts derived from cue times;
     - one function per scene;
     - floor line at y 860, Walt's feet at y ≈ 885, scale ≈ 0.92;
     - subtitles in a band at y 942–1022 (46 px), the disclaimer at y 1052;
     - chips top right at y 36–92;
     - a 0.12 s cream flash on each cut and a slow 2.5 % zoom per scene;
     - 3-sample blur that never crosses a cut.
   - Drive Walt with `anim15.Actor`, as `short1.py` does: expression blends, eyes leading the head, blinks, breathing, springs, gestures. Use `walt15` options as needed: `held=(side, fn)` for a prop, `dangle` when he is lifted, `brow`.
   - `coldopen15.py` carries an older inline copy of the same engine. Do not copy that part into new chapters; import `anim15`.
   - Give each chapter its own set and props, and keep the tempo rules.
7. **Test frames.** Check every scene before rendering.
   - Labels overlapping, text in the subtitle band.
   - Hands crossing in front of the body, elbows that flip sides.
   - Pauses with nothing moving where the tempo wants a hold, and holds that run long.
8. **Build.**
   - Follow the `build15.sh` pattern: voice → `events` → `sound.py` → two chunks in parallel → mux.
   - Render costs about 3 s per second of film on 2 processes, so render per chapter.
   - Check the duration, −15 LUFS (±0.5), and a contact sheet of one frame per second from the final file.
   - Measure motion: `python3 motion_scan.py <mp4> 480 270 0.85`. Still stretches belong only where the tempo wants a hold, after a number or a stamp.
   - Measure word times: `python3 align_check.py`. Fix in the script any key word that is more than about 0.25 s off.
9. **Deliver.** Send the mp4. In the same message:
   - the 9-point authenticity check from `growth-plan-decisions.md`, written out: what is this chapter's own;
   - what was not checked: you cannot hear the film, loudness is measured;
   - figures that expire.
   - Titles and thumbnails go as an image when the owner asks, or when the episode is near done. Publishing texts (description with chapters, sources, disclaimer, end screen) go only when asked.
10. **Record.**
    - Write the chapter's code and `claude/walt-cartoon/<episode>-<chapter>-notes.md` to the Project: status, the owner's verdicts in his words, script, scenes, sources, the 9-point check, lessons.
    - Add a row to `claude/hook-registry.md` for each new cold open.
    - Put every owner decision into `claude/growth-plan-decisions.md`.
11. **Join (its own session, when every chapter is approved).** Reference: `claude/walt-cartoon/paycheck-join-notes.md`, code in `claude/walt-cartoon/paycheck-join/`.
    - Rebuild every part from the Project code. A part that does not change must come out with the MD5 written in its notes; then the approved file is what goes into the film.
    - A change to a finished part goes in as a patch script (see the lessons). After a change of voice speed or of a spoken figure, run `cutscan.py` (it compares every beat under the old and the new word times) and look at a test frame of every changed figure.
    - Join with `join.py`: each part's `out/pic.mp4` and `out/mix.wav`; the 0.12 s cream flash on the first frames of every chapter, as on every other cut; all other frames copied without re-encoding; the sound encoded once.
    - Check the whole film: frame count and evenly spaced frame times (`join.py` asserts both), copied frames identical to the parts, loudness, still stretches (`motion_scan_stream.py`), the frames round every join, and every figure against the other chapters (what one chapter says and shows against the rest).
    - Deliver the full file, a 720p copy for the phone and the start time of every chapter; write `claude/walt-cartoon/<episode>-join-notes.md` with the 9-point check for the whole episode.

## Lessons so far
- **Hands:**
  - Shape switches in mid-move, mirrored flips and elbows that change sides read as bad animation.
  - Screen-aligned round mitts with gestures that grow out read as smooth.
  - Hands never cross in front of the body.
  - Hands on the cheeks sit below the eyes.
- **Tempo:** the owner judged v2 "too fast for long-form" and v3 "too slow"; v4 is the target. If a chapter feels slow, shorten the pauses first, not the moves.
- **Props stay in hand:** a prop does not vanish from a hand in one frame.
- **Shadows:** a shadow stays on the floor when Walt is lifted.
- **A chapter can use an earlier one as a library:** `import ch1 as K` gives the strip, the pencil, `wipe`, and the finished plate (`K.plate_sheet(c, K.TEND + 1.6)`); it needs chapter 1's `ch1.py`, `script-ch1.json` and `cues.json` in a folder next to it. `paycheck-ch3/ch3.py` is the newest pattern.
- **Subtitle breaks:** a `|` in `show` forces the phrase break there (`_chunks()` in `ch3.py`); the automatic break can split a phrase badly.
- **The plate is crowded above the specimen** (the "withheld before payday" bracket): new labels go on the pieces themselves.
- **Motion measurement does not see thin lines or dashed outlines:** when a cue carries only those, the character must do something large.
- **A long spoken number leaves the picture still** if its label appears on the first word: let something count up or fill while the number is said, ending on its last word (`paycheck-ch5/ch5.py`, the segments under the stairs).
- **Kokoro misreads some ordinary words** ("lives" as the noun): check the phonemes of every sentence, not only of technical terms.
- **A small Walt (scale 0.4) cannot walk:** the rig has no walk cycle. Move him in short hops (0.36 s, 36 px up, 56 px sideways); `lift` and `feet_lift` are in body units, so divide pixels by the scale.
- **A change to a finished chapter** is kept as a patch script with an `assert` on every replacement (`paycheck-ch5/patch_r.py`), saved as a file, not typed into the shell.
- **How the paycheck episode rounds** (approved with the whole film, 6.12.2026): weekly amounts in whole dollars with "≈", yearly amounts in thousands ("≈ $64K"); a published figure such as $1,232 stays; a document on screen (a pay stub) shows whole dollars with a note "rounded to $1"; chips start with "exact:". Figures that are added or subtracted on screen are rounded to the same step, with an `assert` that the rounded figures still add up.
- **A rounded label can be longer than the exact one** ("about $91" for "$91.23", a chip with "exact:"): check it against whatever stands beside it.
- **A new voice speed moves beats that hang on absolute times or on the end of a cue.** A move can then start before the one it used to follow, or run into a cut; `paycheck-join/cutscan.py` lists them.
- **Joining:** a piece cut with `-ss ... -c copy` breaks the frame times at the join; enter the same file at a keyframe with `inpoint` in the concat list. `ffmpeg -ss t` returns the first frame at or after `t`.

## Content rules
- Educational only: no advice, no guarantees.
- Every figure has a source; the disclaimer is never dropped.
- Walt never claims to be an expert.
- No real people, no brand characters, no copied scripts or other creators' visuals.