# Wallet Anatomy: chat-made finance Shorts

The code that makes the channel's finance Shorts in format standard v1 ("The Swap" format): 1080 x 1920, 60 fps, black and gold, voice Kokoro `am_echo`, voice plus code-made effects, no music.

**The format is locked.** Nothing in `kit/` changes unless the channel owner says so in words. The rules are in the claude.ai Project "video automation": `claude/format-standard-v1.md`, `claude/chat-kit/README.md`, `claude/film-log.md`, `claude/hook-registry.md`.

## Layout
| Path | What it is |
|---|---|
| `kit/` | engine, voice, pace, sound, checks, `build.sh`, and the reference film (`scene_the_swap.py`, `script_the_swap.json`) |
| `films/<name>/` | `scene.py` and `script.json` of each film made after the reference |
| `tools/align.py` | measurement only: forced alignment of the voice against the kit's estimated word times |
| `setup.sh` | installs the Python packages and downloads the voice model |

## A fresh workspace
1. `bash setup.sh` (the model download needs the owner's yes).
2. Prove the kit: in an empty folder, copy `kit/scene_the_swap.py` to `scene.py` and `kit/script_the_swap.json` to `script.json`, then `bash <repo>/kit/build.sh the-swap`. Expect 3,102 frames, 51.70 s, -15.5 LUFS; decoded picture MD5 `6ce42839411ddacd86f7040cb02253f6`, decoded sound MD5 `06b5b692c39285d8e42a632533f36e0b` (`ffmpeg -i out/the-swap.mp4 -map 0:v -f md5 -`, and `-map 0:a`).

## A new film
1. Read the hook registry and pick a mechanism that is not there. Check every figure by web search and keep the sources.
2. Write `script.json` (20 cues, the fixed order, figures as words, 175 to 195 words).
3. In the film folder: `python3 <repo>/kit/tts.py script.json && python3 <repo>/kit/fit.py`, then `python3 <repo>/tools/align.py` and fix any cue whose words are far from the measurement by moving punctuation or rewording.
4. Copy the scene of the closest film to `scene.py`; change only the wire models, the words, the figures and the word keys.
5. `KIT=<repo>/kit python3 scene.py test T1 T2 T3 T4` for every station, then `bash <repo>/kit/build.sh <name>`.
6. Look at `out/cs*.jpg`, fix, build again, send the film with the publishing texts, add it to the log and the registry, commit the film folder here.
