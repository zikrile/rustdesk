#!/usr/bin/env python3
"""Pasang logo MyRemote konsep 2 (Dua Perangkat) ke ikon Android, Windows, dan aset Flutter."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
S = 4
N = 1024
CREAM = (245, 240, 232, 255)
CHARCOAL = (35, 32, 28, 255)
TERRA = (201, 111, 74, 255)
CLEAR = (0, 0, 0, 0)


def tf(scale=1.0, cx=512, cy=512):
    """Transformasi koordinat konsep 1024 -> kanvas, diskalakan dari titik tengah."""
    def f(x, y):
        return ((cx + (x - 512) * scale) * S, (cy + (y - 512) * scale) * S)
    return f


def glyph(d, scale=1.0, mono=False, cy=512):
    f = tf(scale, cy=cy)
    cream = CREAM
    terra = CREAM if mono else TERRA

    def rr(box, radius, **kw):
        x0, y0 = f(box[0], box[1]); x1, y1 = f(box[2], box[3])
        if "width" in kw:
            kw["width"] = int(kw["width"] * S * scale)
        d.rounded_rectangle([x0, y0, x1, y1], radius=radius * S * scale, **kw)

    def line(pts, width, fill):
        d.line([f(x, y) for x, y in pts], fill=fill, width=int(width * S * scale), joint="curve")
        r = width * S * scale / 2
        for x, y in pts:
            px, py = f(x, y)
            d.ellipse([px - r, py - r, px + r, py + r], fill=fill)

    rr((150, 240, 760, 700), 56, outline=cream, width=44)
    line([(110, 790), (800, 790)], 44, cream)
    rr((640, 420, 890, 860), 64, fill=CHARCOAL, outline=cream, width=40)
    cur = [(395, 360), (395, 600), (470, 525), (520, 640), (590, 610), (540, 500), (640, 500)]
    d.polygon([f(x, y) for x, y in cur], fill=terra)
    px, py = f(765, 790); r = 26 * S * scale
    d.ellipse([px - r, py - r, px + r, py + r], fill=cream)


def base(bg=CLEAR):
    img = Image.new("RGBA", (N * S, N * S), bg)
    return img, ImageDraw.Draw(img)


def done(img, size):
    return img.resize((size, size), Image.LANCZOS)


def full_rounded():
    img, d = base()
    d.rounded_rectangle([72 * S, 72 * S, 952 * S, 952 * S], radius=220 * S, fill=CHARCOAL)
    glyph(d)
    return img


def full_bleed():
    img, d = base(CHARCOAL)
    glyph(d, scale=1.06)
    return img


def round_icon():
    img = full_bleed()
    mask = Image.new("L", (N * S, N * S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, N * S, N * S], fill=255)
    out = Image.new("RGBA", (N * S, N * S), CLEAR)
    out.paste(img, (0, 0), mask)
    return out


def foreground():
    img, d = base()
    glyph(d, scale=0.74)
    return img


def stat():
    img, d = base()
    glyph(d, scale=0.92, mono=True)
    return img


def font(size):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()


def lockup(text_color):
    img = Image.new("RGBA", (1200 * 2, 240 * 2), CLEAR)
    icon = done(full_rounded(), 220 * 2)
    img.paste(icon, (10 * 2, 10 * 2), icon)
    d = ImageDraw.Draw(img)
    d.text((255 * 2, 58 * 2), "MyRemote", font=font(112 * 2), fill=text_color)
    return img.resize((1200, 240), Image.LANCZOS)


def identity():
    """Nama MyRemote + applicationId, idempoten (aman dijalankan di CI dari source upstream)."""
    edits = [
        ("libs/hbb_common/src/config.rs", 'RwLock::new("RustDesk".to_owned())', 'RwLock::new("MyRemote".to_owned())'),
        ("flutter/android/app/src/main/AndroidManifest.xml", 'android:label="RustDesk"', 'android:label="MyRemote"'),
        ("flutter/android/app/src/main/AndroidManifest.xml", 'android:label="RustDesk Input"', 'android:label="MyRemote Input"'),
        ("flutter/android/app/build.gradle", 'applicationId "com.carriez.flutter_hbb"', 'applicationId "site.dasar.myremote"'),
        ("flutter/windows/runner/main.cpp", 'std::wstring app_name = L"RustDesk";', 'std::wstring app_name = L"MyRemote";'),
        ("flutter/windows/runner/Runner.rc", 'VALUE "FileDescription", "RustDesk Remote Desktop"', 'VALUE "FileDescription", "MyRemote Remote Desktop"'),
        ("flutter/windows/runner/Runner.rc", 'VALUE "ProductName", "RustDesk"', 'VALUE "ProductName", "MyRemote"'),
    ]
    for rel, old, new in edits:
        p = REPO / rel
        text = p.read_text()
        if new in text:
            continue
        assert old in text, f"{rel}: pola tidak ditemukan: {old}"
        p.write_text(text.replace(old, new))
        print("identitas:", rel)


def main():
    identity()
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    res = REPO / "flutter/android/app/src/main/res"
    bleed, rnd, fg, st = full_bleed(), round_icon(), foreground(), stat()
    for name, size in densities.items():
        folder = res / f"mipmap-{name}"
        done(bleed, size).save(folder / "ic_launcher.png")
        done(rnd, size).save(folder / "ic_launcher_round.png")
        done(fg, int(size * 2.25)).save(folder / "ic_launcher_foreground.png")
        done(st, size // 2).save(folder / "ic_stat_logo.png")
    (res / "values/ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        '    <color name="ic_launcher_background">#23201C</color>\n</resources>\n')

    ico_sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40),
                 (48, 48), (64, 64), (96, 96), (128, 128), (256, 256)]
    done(full_rounded(), 256).save(
        REPO / "flutter/windows/runner/resources/app_icon.ico", sizes=ico_sizes)

    assets = REPO / "flutter/assets"
    done(full_rounded(), 512).save(assets / "icon.png")
    lockup(CHARCOAL).save(assets / "logo.png")
    lockup(CHARCOAL).save(assets / "logo_light.png")
    lockup(CREAM).save(assets / "logo_dark.png")
    (assets / "icon.svg").write_text(SVG)
    print("logo terpasang: Android, Windows .ico, aset Flutter")


SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
  <rect x="72" y="72" width="880" height="880" rx="220" fill="#23201C"/>
  <rect x="150" y="240" width="610" height="460" rx="56" fill="none" stroke="#F5F0E8" stroke-width="44"/>
  <line x1="110" y1="790" x2="800" y2="790" stroke="#F5F0E8" stroke-width="44" stroke-linecap="round"/>
  <rect x="640" y="420" width="250" height="440" rx="64" fill="#23201C" stroke="#F5F0E8" stroke-width="40"/>
  <polygon points="395,360 395,600 470,525 520,640 590,610 540,500 640,500" fill="#C96F4A"/>
  <circle cx="765" cy="790" r="26" fill="#F5F0E8"/>
</svg>
"""

if __name__ == "__main__":
    main()
