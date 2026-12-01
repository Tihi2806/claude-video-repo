"""Sound for a chat-kit film, made in code: effects placed from events.json, the voice on top.
Locked defaults: effects only (G_SFX=0.27), NO music bed (G_BED=0): the CEO adds the platform's sound in the app.
Optional bed for tests: G_BED=0.11 BED=ep (electric piano) or BED=pad.
usage: python3 sound.py events.json voice.wav outdir
Writes stem_voice.wav, stem_sfx.wav, stem_bed.wav (48 kHz stereo, at mix gain) and premix.wav (their sum)."""
import json, sys, math, os
import numpy as np, soundfile as sf
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)

def t_(dur): return np.arange(int(dur * SR)) / SR
def expenv(dur, tau, att=0.002):
    t = t_(dur); return np.minimum(1, t / att) * np.exp(-t / tau)
def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, "highpass", fs=SR, output="sos"), x)
def sweep(f0, f1, dur, curve=1.0):
    t = t_(dur); u = (t / dur) ** curve
    f = f0 * (f1 / f0) ** u
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def norm(x, peak=1.0): return x * (peak / (np.abs(x).max() + 1e-9))

# ------------------------------------------------------------ the palette
def whoosh(pitch=1.0, dur=0.46):
    n = rng.standard_normal(int(dur * SR)); t = t_(dur); u = t / dur
    fc = 350 + 2600 * np.sin(np.pi * u) ** 1.5              # centre rises then falls
    y = np.zeros_like(n); lo = bd = 0.0; q = 0.9
    for i in range(len(n)):                                  # state-variable band-pass, moving centre
        f = 2 * math.sin(math.pi * min(fc[i] * pitch, 9000) / SR)
        hi_ = n[i] - lo - q * bd; bd += f * hi_; lo += f * bd; y[i] = bd
    return norm(y * np.sin(np.pi * u) ** 2, 0.55)

def thud(pitch=1.0):
    body = sweep(150 * pitch, 46 * pitch, 0.32, 0.5) * expenv(0.32, 0.085)
    slap = bp(rng.standard_normal(int(0.05 * SR)), 900, 3200) * expenv(0.05, 0.012)
    y = body.copy(); y[:len(slap)] += 0.35 * slap
    return norm(y, 0.66)

def pop(pitch=1.0):
    return norm(sweep(430 * pitch, 900 * pitch, 0.09) * expenv(0.09, 0.028, 0.003), 0.5)

def tick(pitch=1.0):
    y = np.sin(2 * np.pi * 1900 * pitch * t_(0.03)) * expenv(0.03, 0.006, 0.0005)
    return norm(y, 0.32)

def coin(pitch=1.0):
    t = t_(0.32); y = np.zeros_like(t)
    for f, a, tau in ((2637, 1.0, 0.11), (3951, 0.6, 0.08), (5919, 0.3, 0.05)):
        y += a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / tau)
    y[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return norm(y, 0.4)

def ding(pitch=1.0):
    t = t_(0.7); y = np.zeros_like(t)
    for f, a, tau in ((1046.5, 1.0, 0.28), (1568.0, 0.5, 0.22), (2093.0, 0.25, 0.15)):
        y += a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / tau)
    y[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return norm(y, 0.5)

def step(pitch=1.0):                                         # a numbered step lights: two rising notes
    a, b = ding(0.75 * pitch), ding(1.0 * pitch)
    y = np.zeros(len(b) + int(0.09 * SR)); y[:len(a)] += 0.7 * a; y[int(0.09 * SR):] += b
    return norm(y, 0.55)

def lock(pitch=1.0):
    c = hp(rng.standard_normal(int(0.012 * SR)), 2500) * expenv(0.012, 0.003, 0.0003)
    r = np.sin(2 * np.pi * 3100 * pitch * t_(0.05)) * expenv(0.05, 0.012)
    y = np.zeros(int(0.09 * SR)); y[:len(c)] += c; y[int(0.03 * SR):int(0.03 * SR) + len(r)] += 0.5 * r
    c2 = hp(rng.standard_normal(int(0.012 * SR)), 1800) * expenv(0.012, 0.004, 0.0003)
    y[int(0.035 * SR):int(0.035 * SR) + len(c2)] += 0.8 * c2
    return norm(y, 0.5)

def paper(pitch=1.0):
    n = bp(rng.standard_normal(int(0.09 * SR)), 1800 * pitch, 6500)
    t = t_(0.09); y = n * np.sin(np.pi * t / 0.09) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 55 * t))
    return norm(y, 0.3)

def rise(pitch=1.0, dur=1.0):
    t = t_(dur); u = t / dur
    y = sweep(280 * pitch, 880 * pitch, dur, 1.4) * (0.25 + 0.75 * u) * np.minimum(1, (1 - u) / 0.04) * np.minimum(1, u / 0.05)
    y *= 0.75 + 0.25 * np.sin(2 * np.pi * (6 + 10 * u) * t)
    return norm(y, 0.3)

def slide(pitch=1.0):
    n = bp(rng.standard_normal(int(0.5 * SR)), 300, 1400); u = t_(0.5) / 0.5
    return norm(n * np.sin(np.pi * u) ** 1.5, 0.3)

def shimmer(pitch=1.0):
    dur = 0.9; t = t_(dur); u = t / dur; y = np.zeros_like(t)
    for k, f in enumerate((1318.5, 1976.0, 2637.0)):
        y += np.sin(2 * np.pi * np.cumsum(f * (1 + 0.35 * u)) / SR + k) * (0.6 + 0.4 * np.sin(2 * np.pi * (5 + k) * t))
    return norm(y * np.sin(np.pi * u) ** 1.2, 0.3)

def fall(pitch=1.0):
    dur = 0.65; t = t_(dur); u = t / dur
    y = sweep(720 * pitch, 110 * pitch, dur, 0.8) * (1 - 0.6 * u) * np.minimum(1, u / 0.03) * np.minimum(1, (1 - u) / 0.1)
    return norm(y * (0.8 + 0.2 * np.sin(2 * np.pi * 14 * t)), 0.4)

def rumble(pitch=1.0):
    dur = 0.8; t = t_(dur); u = t / dur
    y = lp(rng.standard_normal(len(t)), 110, 4) * 3 + 0.6 * np.sin(2 * np.pi * 52 * t)
    return norm(y * np.minimum(1, u / 0.05) * (1 - u) ** 1.5, 0.75)

def print_(pitch=1.0):
    n = bp(rng.standard_normal(int(0.11 * SR)), 1400, 4200); t = t_(0.11)
    y = n * (np.sin(2 * np.pi * 70 * t) > 0) * np.sin(np.pi * t / 0.11)
    k = tick(1.2); y[-len(k):] += k
    return norm(y, 0.36)

def sparkle(pitch=1.0):
    y = np.zeros(int(0.9 * SR))
    for i, p in enumerate((1.0, 1.26, 1.5, 2.0, 2.52)):
        c = coin(p * 0.8); o = int(i * 0.07 * SR); y[o:o + len(c)] += c * (1 - 0.1 * i)
    return norm(y, 0.5)

PAL = dict(whoosh=whoosh, thud=thud, pop=pop, tick=tick, coin=coin, ding=ding, step=step, lock=lock, paper=paper,
           rise=rise, slide=slide, shimmer=shimmer, fall=fall, rumble=rumble, print=print_, sparkle=sparkle)

def place(bus, y, t, gain, pan):
    i = int(round(t * SR)); j = min(bus.shape[0], i + len(y))
    if i >= bus.shape[0] or i < 0: return
    a = (pan + 1) * math.pi / 4                               # constant-power pan
    bus[i:j, 0] += y[:j - i] * gain * math.cos(a) * 1.414
    bus[i:j, 1] += y[:j - i] * gain * math.sin(a) * 1.414

# ------------------------------------------------------------ the bed: one chord per station, a soft pulse
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"))}
def hz(name):
    return NOTE[name[:-1]] * 2 ** (int(name[-1]) - 4)
CHORDS = dict(A=("D3", "A3", "E4", "F4"), B=("Bb2", "F3", "D4", "A4"), C=("F3", "C4", "A4", "E4"), D=("C3", "G3", "E4", "D4"),
              E=("A2", "E3", "C4", "G4"), F=("G2", "D3", "Bb3", "F4"), G=("Bb2", "F3", "D4", "C4"), H=("F3", "C4", "A4", "G4"))

def bed(stations, dur):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    edges = [s["t"] for s in stations] + [dur]
    for k, s in enumerate(stations):
        a, b = edges[k], edges[k + 1]
        g = np.clip((t - (a - 0.35)) / 0.7, 0, 1) * np.clip(((b + 0.35) - t) / 0.7, 0, 1)   # cross-fade at each whip
        if k == 0: g = np.clip(t / 1.2, 0, 1) * np.clip(((b + 0.35) - t) / 0.7, 0, 1)
        if k == len(stations) - 1: g = np.clip((t - (a - 0.35)) / 0.7, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
        pad = np.zeros((n, 2))
        for i, name in enumerate(CHORDS[s["name"]]):
            f = hz(name)
            for det, ch in ((-0.25, 0), (0.25, 1)):
                ph = 2 * np.pi * (f * (1 + det / 100)) * t + i
                v = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
                pad[:, ch] += v * (0.8 + 0.2 * np.sin(2 * np.pi * (0.11 + 0.03 * i) * t + i)) / (1 + 0.5 * i)
        out += pad * g[:, None] * 0.5
        # pulse: eighth notes at 100 BPM on the chord tones, an octave up
        beat = 60 / 100 / 2; notes = CHORDS[s["name"]]
        m = int(math.ceil(a / beat))
        while m * beat < b:
            tt = m * beat; f = hz(notes[(m * 3) % len(notes)]) * 2
            e = t_(0.3); y = (np.sin(2 * np.pi * f * e) + 0.3 * np.sin(4 * np.pi * f * e)) * expenv(0.3, 0.09, 0.004)
            place(out, y, tt, 0.16 * (1.0 if m % 2 == 0 else 0.7), 0.35 * (1 if m % 2 else -1))
            m += 1
    out[:, 0] = lp(out[:, 0], 2600); out[:, 1] = lp(out[:, 1], 2600)
    return out

def epiano(f, dur=1.6):
    """warm electric-piano note: a sine bent by a decaying modulator, slow decay"""
    t = t_(dur); idx = 1.6 * np.exp(-t / 0.22) + 0.25
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.75)
    y += 0.12 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.08)          # soft tine at the attack
    y[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR)); y[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return y

def bed2(stations, dur, bpm=104):
    """electric-piano bed: our own chord per station, stabs on a 3-3-2 pattern, a soft held root underneath"""
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); beat = 60 / bpm
    edges = [s["t"] for s in stations] + [dur]
    for k, s in enumerate(stations):
        a, b = edges[k], edges[k + 1]; notes = CHORDS[s["name"]]
        g = np.clip((t - (a - 0.2)) / 0.4, 0, 1) * np.clip(((b + 0.2) - t) / 0.4, 0, 1)
        root = hz(notes[0]) / (2 if hz(notes[0]) > 110 else 1)
        sub = (np.sin(2 * np.pi * root * t) + 0.3 * np.sin(4 * np.pi * root * t)) * g * 0.10
        out[:, 0] += sub; out[:, 1] += sub
        bar = 0
        while a + bar * 4 * beat < b:
            for j, off in enumerate((0.0, 1.5, 3.0)):
                tt = a + (bar * 4 + off) * beat
                if tt >= b - 0.05: break
                for i, name in enumerate(notes):
                    if j == 1 and i == 0: continue                         # middle stab without the low note
                    y = epiano(hz(name) * (1 if i == 0 else 2)) * (0.42 if i == 0 else 0.36) * (1.0 if j == 0 else 0.75)
                    place(out, y, tt + 0.006 * i, 1.0, (-0.35, 0.1, 0.35, -0.1)[i % 4])
            bar += 1
    trem = 0.5 * (1 + 0.35 * np.sin(2 * np.pi * 4.6 * t))                   # slow left-right tremolo
    out[:, 0] *= 0.65 + trem * 0.5; out[:, 1] *= 0.65 + (1 - trem) * 0.5
    out[:, 0] = lp(out[:, 0], 3200, 2); out[:, 1] = lp(out[:, 1], 3200, 2)
    out *= (np.clip(t / 0.8, 0, 1) * np.clip((dur - t) / 1.5, 0, 1))[:, None]
    return out

def rms_db(x): return 20 * math.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2)))))

if __name__ == "__main__":
    evf, voicef, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    G_SFX = float(os.environ.get("G_SFX", "0.27")); G_BED = float(os.environ.get("G_BED", "0")); G_VOICE = float(os.environ.get("G_VOICE", "1.0"))
    D = json.load(open(evf)); dur = D["duration"]; n = int(dur * SR)
    v, sr = sf.read(voicef); v = v if v.ndim == 1 else v.mean(1)
    v = signal.resample_poly(v, SR, sr)[:n]; v = np.pad(v, (0, n - len(v)))
    voice = np.stack([v, v], 1) * G_VOICE
    sfx = np.zeros((n, 2)); cache = {}
    for e in D["events"]:
        key = (e["kind"], round(e.get("pitch", 1.0), 3), e.get("dur"))
        if key not in cache:
            kw = dict(pitch=e.get("pitch", 1.0))
            if e.get("dur"): kw["dur"] = e["dur"]
            cache[key] = PAL[e["kind"]](**kw)
        place(sfx, cache[key], e["t"], e["gain"], e["pan"])
    sfx *= G_SFX
    b = (bed2 if os.environ.get("BED", "ep") == "ep" else bed)(D["stations"], dur) * G_BED
    # duck effects and bed under the voice: up to DUCK dB while a word is being spoken
    DUCK = float(os.environ.get("DUCK", "4.0"))
    env = np.sqrt(np.maximum(lp(v * v, 8), 0)); d = np.clip(env / 0.06, 0, 1)
    duck = 10 ** (-DUCK * d / 20)
    sfx *= duck[:, None]; b *= duck[:, None]
    os.makedirs(outdir, exist_ok=True)
    for name, x in (("stem_voice", voice), ("stem_sfx", sfx), ("stem_bed", b), ("premix", voice + sfx + b)):
        sf.write(f"{outdir}/{name}.wav", x, SR, subtype="PCM_24")
    print("events", len(D["events"]), "kinds", sorted({e["kind"] for e in D["events"]}))
    print("peaks dBFS  voice %.1f  sfx %.1f  bed %.1f  premix %.1f" % tuple(20 * math.log10(np.abs(x).max() + 1e-9) for x in (voice, sfx, b, voice + sfx + b)))
