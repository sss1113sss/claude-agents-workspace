"""Ставит логотип SAID в угол ролика и добавляет заставку в конце.
.venv/Scripts/python sign.py вход.mp4 выход.mp4 [--ink=от-до:dark ...]   (pip install imageio-ffmpeg numpy pillow)
Вертикальный ролик: слева сверху. Горизонтальный: справа снизу. --ink=6.5-10:dark ставит тёмный знак на светлом фоне в эти секунды."""
import re, subprocess, sys
from pathlib import Path
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageFilter
R = Path(__file__).resolve().parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
src, out = sys.argv[1:3]; SR = 48000
marks = [(*map(float, a[6:].split(":")[0].split("-")), a.split(":")[1]) for a in sys.argv[3:] if a.startswith("--ink=")]
info = subprocess.run([FF, "-i", src], capture_output=True).stderr.decode("utf-8", "replace")
W, H = map(int, re.search(r"Video:.*? (\d{3,4})x(\d{3,4})", info).groups()); assert " 30 fps" in info and W % 2 == H % 2 == 0, info
def yuv(rgb):  # bt709, ограниченный диапазон
    r, g, b = (np.asarray(rgb, np.float32)[..., i] / 255 for i in range(3)); y = .2126 * r + .7152 * g + .0722 * b
    return 16 + 219 * y, 128 + 224 * (b - y) / 1.8556, 128 + 224 * (r - y) / 1.5748
half = lambda p: (p[0::2, 0::2] + p[1::2, 0::2] + p[0::2, 1::2] + p[1::2, 1::2]) / 4
def layer(im):
    a = np.asarray(im.convert("RGBA"), np.float32); al = a[..., 3] / 255; y, u, w = yuv(a)
    ah = half(al); safe = np.maximum(ah, 1e-4)
    return (y * al, al), (half(u * al), ah), (half(w * al), ah), safe
def put(planes, L, x, y):
    for p, (c, a), s in zip(planes, L[:3], (1, 2, 2)):
        h, w = a.shape; q = p[y // s:y // s + h, x // s:x // s + w]; q[:] = np.clip(q * (1 - a) + c + .5, 0, 255).astype(np.uint8)
def corner(ink):
    m = Image.open(R / f"said-{ink}.png").convert("RGBA"); m = m.crop(m.getbbox()); w = 170 if H > W else 190; m = m.resize((w, round(w * m.height / m.width)), Image.LANCZOS)
    c = Image.new("RGBA", ((w + 48) // 2 * 2, (m.height + 48) // 2 * 2))
    if ink == "light":  # мягкая тень: знак виден и на небе
        sh = Image.new("RGBA", c.size); sh.paste((0, 0, 0, 120), (24, 27), m.getchannel("A").point(lambda q: q * 120 // 255)); c = sh.filter(ImageFilter.GaussianBlur(7))
    c.alpha_composite(m, (24, 24)); return c
C = {k: corner(k) for k in ("light", "dark")}; LC = {k: layer(c) for k, c in C.items()}
cw, ch = C["light"].size; X, Y = (40, 126) if H > W else ((W - cw - 30) // 2 * 2, (H - ch - 20) // 2 * 2)
card = sorted((R / ("card-v" if H > W else "card-h")).glob("*.*"))
# звук: ролик, затем два удара заставки
def pcm(p): return np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(p), "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16).reshape(-1, 2) / 32768
def hit(name, rate, db):
    if not (R / "sound" / name).exists():  # записанного звука нет: глухой удар из кода
        q = np.arange(SR // 3) / SR; x = np.sin(2 * np.pi * (55 * rate * q + 60 * rate * (1 - np.exp(-q * 30)) / 30)) * np.exp(-q * 16) * np.minimum(1, q * 800)
        return np.stack([x, x], 1) * 10 ** (db / 20)
    x = pcm(R / "sound" / name); i = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    x = x[max(0, int(np.argmax(np.abs(x).max(1) > .2 * np.abs(x).max())) - 60):]; return x / np.abs(x).max() * 10 ** (db / 20)
dec = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
tmp = str(out) + ".pcm"
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out) + ".v.mp4"], stdin=subprocess.PIPE)
N = W * H * 3 // 2; n = 0; last = None
def planes(b): return b[:W * H].reshape(H, W), b[W * H:W * H * 5 // 4].reshape(H // 2, W // 2), b[W * H * 5 // 4:].reshape(H // 2, W // 2)
while len(raw := dec.stdout.read(N)) == N:
    last = np.frombuffer(raw, np.uint8).copy(); t = n / 30; ink = next((k for a, b, k in marks if a <= t < b), "light")
    put(planes(last), LC[ink], X, Y); enc.stdin.write(last.tobytes()); n += 1
for p in card:
    f = last.copy(); put(planes(f), layer(Image.open(p)), 0, 0); enc.stdin.write(f.tobytes())
enc.stdin.close(); assert enc.wait() == 0 and dec.wait() == 0
T = (n + len(card)) * SR // 30; a = np.zeros((T, 2)); s = pcm(src)[:n * SR // 30]; k = min(len(s), 2400); s = s.copy(); s[-k:] *= np.linspace(1, 0, k)[:, None]; a[:len(s)] += s
for fr, x in ((9, hit("mixkit-2070.wav", .55, -5)), (9, hit("mixkit-2182.wav", .7, -11)), (27, hit("mixkit-2070.wav", 1.25, -11))):
    i = (n + fr) * SR // 30; x = x[:T - i]; a[i:i + len(x)] += x
a[-9600:] *= np.linspace(1, 0, 9600)[:, None]; Path(tmp).write_bytes((np.clip(a, -.97, .97) * 32767).astype("<i2").tobytes())
subprocess.run([FF, "-v", "error", "-y", "-i", str(out) + ".v.mp4", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-c:v", "copy", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
Path(tmp).unlink(); Path(str(out) + ".v.mp4").unlink(); print(Path(out).name, n, "+", len(card), "кадров", round(Path(out).stat().st_size / 1e6, 1), "МБ")
