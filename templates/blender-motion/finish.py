"""Звук из физики и сборка MP4: python finish.py out/burst out/имя.mp4   (нужны numpy и ffmpeg из Remotion)"""
import json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent; FF = [str(R.parent / "chorsu-motion/node_modules/.bin/remotion.cmd"), "ffmpeg", "-v", "error", "-y"]
run = lambda *c: subprocess.run([*FF, *map(str, c)], cwd=R.parent / "chorsu-motion", check=True)
frames, out = (R / x for x in sys.argv[1:3]); n = len(list(frames.glob("*.jpg"))); SR = 48000; L = n * SR // 30
def load(p, ss=0):
    run("-ss", ss, "-i", p, "-ac", 2, "-ar", SR, "-t", 12, R / "out/_a.wav")
    with wave.open(str(R / "out/_a.wav")) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768
s = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
T = [1.0]
for f in range(1, n): T.append(T[-1] + 2 * (1 - .82 * (s((f - 30) / 8) - s((f - 84) / 12))))   # как speed() в burst.py
film = lambda t: float(np.interp(t, T, range(n)))
rec = np.array(json.loads((R / "out/burst_sim.json").read_text()))[:, :, :3]; v = np.diff(rec[:, :, 2], axis=0)
hits = sorted((film(f + 1), -v[f - 1, i], rec[f, i, 0]) for i in range(rec.shape[1]) for f in range(2, len(v)) if v[f-1, i] < -.03 and v[f, i] > -.004 and -.05 < rec[f, i, 2] < .35 and f < T[-1])
fx = np.zeros((L, 2)); info = json.loads((R / "assets/sound/sfx.json").read_text(encoding="utf-8")); bank = {k: load(R / "assets/sound" / f"{k}.wav") for k in ("mixkit-3124", "mixkit-2070", "mixkit-2182", "mixkit-2384")}
def put(frame, k, db, rate=1, pan=0):
    x = bank[k]; i = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); x = x / np.abs(x).max() * 10 ** (db / 20) * [1 - max(0, pan), 1 + min(0, pan)]
    a = max(0, int(frame / 30 * SR - info[k]["leadMs"] / 1000 / rate * SR)); x = x[:max(0, L - a)]; fx[a:a + len(x)] += x
put(film(14), "mixkit-3124", -6); put(film(27), "mixkit-2182", -5, .8)
rng = np.random.default_rng(3); last = -9
for f, e, x in hits:
    slow = 1 if f < 31 or f > 90 else .62                                                       # в замедлении удары ниже
    if f - last > .8: put(f, "mixkit-2070", -19 + min(8, e * 60), slow * rng.uniform(.85, 1.35), float(np.clip(x * .35, -.5, .5))); last = f
t = np.arange(L) / SR; bed = load(R / "assets/sound/m-770.mp3", 32.9 - film(27) / 30)[:L]
bed = bed * (np.clip(t / .05, 0, 1) * np.clip((L / SR - t) / .7, 0, 1))[:, None] * np.interp(t * 30, [28, 38, 84, 96], [1, .55, .55, 1])[:, None]
m = bed * .8 + fx; m *= 10 ** (-15 / 20) / np.sqrt((m ** 2).mean()); m = np.where(np.abs(m) > .7, np.sign(m) * (.7 + .22 * np.tanh((np.abs(m) - .7) / .22)), m)
with wave.open(str(R / "out/_mix.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
run("-framerate", 30, "-i", frames / "%04d.jpg", "-i", R / "out/_mix.wav", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-crf", 17, "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out)
print("ударов", len(hits), "пик %.2f" % np.abs(m).max(), "дБ по полсекунды:", *(f"{20*math.log10(math.sqrt((c**2).mean())+1e-5):.0f}" for c in np.array_split(m, 10)))
