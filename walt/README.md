# Walt (Wallet Anatomy): waltkit

The shared code of the Walt films and the first episode, "The Anatomy of a Paycheck". Separate from the Mr. Vault kit in `kit/` and `films/` at the repo root; nothing here touches that format.

State: **Phase 1** of `claude/waltkit-plan-2026-12-08.md` (claude.ai Project "video automation"): the old kit and the ten paycheck parts moved into a package, same bytes as before. Copied from the Mac (`~/walt`) on 8.12.2026 after the review `claude/waltkit-phase1-review-2026-12-08.md`.

| Path | What it is |
|---|---|
| `walt` | one entry: `walt setup`, `walt build <episode>/<part>`, `walt sheet`, `walt rawhash`, `walt py` |
| `waltkit/` | draw, rig, rig2, anim, marks, film, voice, align, sound, build, checks, fonts |
| `episodes/paycheck/` | cold open, chapters 1-8, Short #1: `scenes.py` + `script.json` + `part.json` per part |
| `tools/phase1_*` | the scripts that made the move (every replacement asserted) and the proof ladder |
| `paycheck/ref/` | the Mac reference: MD5 of every layer of every part (valid only in that environment) |

Not here: the Kokoro model (`models/`, downloaded by `walt setup`), the Mac wheels and system libraries, build outputs, the pre-waltkit code.

Fonts in `waltkit/assets/fonts/`: Montserrat, Lora, Caveat (SIL Open Font License) and Special Elite (Apache License 2.0).
