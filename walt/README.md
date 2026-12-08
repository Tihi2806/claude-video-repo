# Walt (Wallet Anatomy): waltkit

The shared code of the Walt films and the first episode, "The Anatomy of a Paycheck". Separate from the Mr. Vault kit in `kit/` and `films/` at the repo root; nothing here touches that format.

State: **Phase 3** of `claude/waltkit-plan-2026-12-08.md` (claude.ai Project "video automation"), on top of Phase 2 (branch `walt-waltkit-phase2`) and Phase 1 (branch `walt-waltkit-phase1`). Phase 3 adds what Walt #2 needs and changes no byte of paycheck: the three fixes from the Phase 2 review (`WALT_TMP` per chat, the environment variables a part reads in `build.json`, an unknown part in `walt verify` is an error), figures and sources in one place (`waltkit.facts`, `walt facts`), props from paycheck as one piece each (`waltkit.props`: pencil, PLATE I, receipt, counter), `walt new` and `walt check`. Copied from the Mac (`~/walt`) on 8.12.2026; notes: `claude/waltkit-phase3-notes-2026-12-08.md`.

| Path | What it is |
|---|---|
| `walt` | one entry: `walt setup`, `walt build <episode>/<part> [--dry]`, `walt join <episode>`, `walt verify <episode>`, `walt approve`, `walt sheet`, `walt rawhash`, `walt new`, `walt check`, `walt facts`, `walt py` |
| `waltkit/` | draw, rig, rig2, anim, marks, film, voice, align, sound, build, join, verify, env, checks (+ `report`: walt check), fonts |
| `waltkit/facts/` | an episode's figures (`episodes/<ep>/figures.py`) and sources (`sources.json`): chips "exact: ...", receipt lines, the description's Sources block, the list for the scheduled number check |
| `waltkit/props/` | `pencil` (the owner's pencil and note), `plate` (PLATE I, numbered dots, leader lines), `receipt`, `counter`; new episodes only, paycheck keeps its own copies |
| `waltkit/tools/new.py` | `walt new <episode> <part>`: the skeleton of a long-form part that builds as it is |
| `tests/facts/`, `tests/props/` | paycheck as data and as props: the same values, chips, receipt lines, description and pixels as paycheck's own code (`walt py tests.facts.test_paycheck`, `walt py tests.props.test_paycheck`) |
| `paycheck/phase3/` | what Phase 3 measured: verify, `--dry`, both tests, `walt check` of all ten parts, the due list and the Sources block from the test data, code MD5 before and after |
| `episodes/paycheck/` | cold open, chapters 1-8, Short #1: `scenes.py` + `script.json` + `part.json` per part; `episode.json` (join order, film name, 2 picture parts) |
| `episodes/paycheck/reference/` | `mac.json`: MD5 of every layer of every part and of the joined film, with the history of every change; `cloud.json`: the approved cloud films of 6.12.2026 |
| `tools/phase1_*`, `tools/phase2_*` | the scripts that made the move and the Phase 2 checks |
| `paycheck/ref/` | the Mac reference of 8.12.2026 as it was made (pre-waltkit code) |
| `paycheck/phase2/` | what Phase 2 measured, step by step (2a-2e) |

In a chat whose commands have a time limit: measure it (`sleep`), then `WALT_BUDGET=<limit - 10> walt build ...`; render goes in steps when it has to, and stops with a message (changing nothing) when one picture part cannot be encoded in time.

Not here: the Kokoro model (`models/`, downloaded by `walt setup`), the Mac wheels and system libraries, build outputs, the pre-waltkit code.

Fonts in `waltkit/assets/fonts/`: Montserrat, Lora, Caveat (SIL Open Font License) and Special Elite (Apache License 2.0).
