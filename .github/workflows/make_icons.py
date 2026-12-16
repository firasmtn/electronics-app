import glob, os
import numpy as np
from PIL import Image, ImageDraw

RES = "android/app/src/main/res"
LEG = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FG = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

src = Image.open("icon-preview.png").convert("RGBA")
a = np.array(src).astype(float)
c1, c2 = a[80, 80, :3], a[432, 432, :3]

# استخراج الشريحة البيضاء فقط
w = np.clip((a[:, :, :3].min(axis=2) - 170) / 65, 0, 1) * (a[:, :, 3] > 200)
ys, xs = np.where(w > 0.5)
box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
alpha = Image.fromarray((w * 255).astype("uint8")).crop(box)
chip = Image.new("RGBA", alpha.size, (255, 255, 255, 255))
chip.putalpha(alpha)

def gradient(n):
    t = np.add.outer(np.arange(n), np.arange(n)) / (2 * (n - 1))
    img = c1 * (1 - t[..., None]) + c2 * t[..., None]
    return Image.fromarray(img.astype("uint8"), "RGB")

for pat in ("drawable*/ic_launcher_foreground.xml", "mipmap-*/*.webp"):
    for f in glob.glob(f"{RES}/{pat}"):
        os.remove(f)

for d, s in LEG.items():
    p = f"{RES}/mipmap-{d}"
    os.makedirs(p, exist_ok=True)
    src.resize((s, s), Image.LANCZOS).save(f"{p}/ic_launcher.png")
    r = src.resize((s, s), Image.LANCZOS)
    m = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    r.putalpha(m.resize((s, s), Image.LANCZOS))
    r.save(f"{p}/ic_launcher_round.png")
    f = FG[d]
    tw = int(f * 0.42)
    th = int(chip.height * tw / chip.width)
    canvas = Image.new("RGBA", (f, f), (0, 0, 0, 0))
    c = chip.resize((tw, th), Image.LANCZOS)
    canvas.paste(c, ((f - tw) // 2, (f - th) // 2), c)
    canvas.save(f"{p}/ic_launcher_foreground.png")
    gradient(f).save(f"{p}/ic_launcher_background.png")

os.makedirs(f"{RES}/mipmap-anydpi-v26", exist_ok=True)
xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
"""
for n in ("ic_launcher", "ic_launcher_round"):
    open(f"{RES}/mipmap-anydpi-v26/{n}.xml", "w").write(xml)
