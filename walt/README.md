# Walt (Wallet Anatomy): waltkit

The shared code of the Walt films and the first episode, "The Anatomy of a Paycheck". Separate from the Mr. Vault kit in `kit/` and `films/` at the repo root; nothing here touches that format.

State: **Phase 2** of `claude/waltkit-plan-2026-12-08.md` (claude.ai Project "video automation"), on top of Phase 1 (branch `walt-waltkit-phase1`: the old kit and the ten paycheck parts moved into a package, same bytes). Phase 2 adds the fixes that change bytes on purpose (only the frame times of the second picture part in chapters 1, 2, 3, 5 and 7, on the Mac), the joined film on the Mac, render in steps, fixed x264 threads, `build.json`, `walt verify` and `walt approve`. Copied from the Mac (`~/walt`) on 8.12.2026; notes: `claude/waltkit-phase2-notes-2026-12-08.md`.

| Path | What it is |
|---|---|
| `walt` | one entry: `walt setup`, `walt build <episode>/<part> [--dry]`, `walt join <episode>`, `walt verify <episode>`, `walt approve`, `walt sheet`, `walt rawhash`, `walt py` |
| `waltkit/` | draw, rig, rig2, anim, marks, film, voice, align, sound, build, join, verify, env, checks, fonts |
| `episodes/paycheck/` | cold open, chapters 1-8, Short #1: `scenes.py` + `script.json` + `part.json` per part; `episode.json` (join order, film name, 2 picture parts) |
| `episodes/paycheck/reference/` | `mac.json`: MD5 of every layer of every part and of the joined film, with the history of every change; `cloud.json`: the approved cloud films of 6.12.2026 |
| `tools/phase1_*`, `tools/phase2_*` | the scripts that made the move and the Phase 2 checks |
| `paycheck/ref/` | the Mac reference of 8.12.2026 as it was made (pre-waltkit code) |
| `paycheck/phase2/` | what Phase 2 measured, step by step (2a-2e) |

In a chat whose commands have a time limit: measure it (`sleep`), then `WALT_BUDGET=<limit - 10> walt build ...`; render goes in steps when it has to, and stops with a message (changing nothing) when one picture part cannot be encoded in time.

Not here: the Kokoro model (`models/`, downloaded by `walt setup`), the Mac wheels and system libraries, build outputs, the pre-waltkit code.

Fonts in `waltkit/assets/fonts/`: Montserrat, Lora, Caveat (SIL Open Font License) and Special Elite (Apache License 2.0).
