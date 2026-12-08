"""[waltkit.sound = rig-v2/sound.py, moved as it is (Phase 1): the run is main(). usage (in the part's build folder): python3 -m waltkit.sound]
voice + small drawn-event sounds -> out/mix.wav (48 kHz stereo, -15 LUFS). Same as the pilot's sound.py."""
import json, numpy as np, soundfile as sf, subprocess, os
def main():
    SR = 48000; os.makedirs("out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice.wav", "-ar", str(SR), "-ac", "1", "out/voice48.wav"], check=True)
    v, _ = sf.read("out/voice48.wav"); v = v / max(1e-6, np.abs(v).max()) * 0.8; fx = np.zeros(len(v) + SR); rng = np.random.default_rng(7)
    def add(t, x): i = int(t * SR); fx[i:i + len(x)] += x[:max(0, len(fx) - i)]
    def tone(f0, f1, d, g, dec):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.exp(-tt * dec); e[:48] *= np.linspace(0, 1, 48); return g * np.sin(ph) * e
    def whoosh(d=0.2, g=0.02):
        n = int(d * SR); x = rng.standard_normal(n); k = np.ones(40) / 40; x = np.convolve(x, k, "same"); x = x / np.abs(x).max(); return g * x * np.sin(np.pi * np.arange(n) / n) ** 2
    for t, k in json.load(open("events.json")):
        if k == "pop": add(t, tone(540, 300, 0.09, 0.07, 38))
        elif k == "step": add(t, tone(240, 150, 0.06, 0.05, 55))
        elif k == "zip":
            n = int(0.26 * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(12) / 12, "same"); x /= np.abs(x).max(); env = np.linspace(0, 1, n) ** 2 * np.exp(-np.linspace(0, 1, n) * 1.5)
            add(t - 0.05, 0.035 * x * env + tone(500, 1600, 0.26, 0.02, 4)[:n])
        elif k == "sparkle": add(t, tone(1900, 1850, 0.25, 0.022, 14)); add(t + 0.07, tone(2500, 2450, 0.25, 0.018, 14))
        elif k == "tick": add(t, tone(1500, 1300, 0.03, 0.035, 120))
        elif k == "thud": add(t, tone(130, 70, 0.16, 0.14, 22))
        else: add(max(0, t - 0.08), whoosh())
    m = v + fx[:len(v)]; sf.write("out/premix.wav", np.stack([m, m], 1), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/premix.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), "out/mix.wav"], check=True)
    r = subprocess.run(["ffmpeg", "-i", "out/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    print([l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:"))][-2:], "duration", round(len(m) / SR, 2))

if __name__ == "__main__": main()
