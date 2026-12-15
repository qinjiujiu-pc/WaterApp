"""Generate assets/app.ico (Windows), assets/app.icns (macOS) and assets/tray.png (menu bar)."""
import os

from PIL import Image, ImageDraw

BASE = 256


def render_app(size: int) -> Image.Image:
    k = size / BASE

    def p(value: float) -> int:
        return int(round(value * k))

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((p(8), p(8), p(BASE - 8), p(BASE - 8)), radius=p(56), fill="#4F7CFF")
    # soft highlight
    d.ellipse((p(30), p(24), p(190), p(170)), fill="#6C93FF")
    d.rounded_rectangle((p(14), p(14), p(BASE - 14), p(BASE - 14)), radius=p(52),
                        outline="#4F7CFF", width=max(1, p(12)))
    # water drop
    cx, cy, r = size * 0.5, size * 0.60, size * 0.235
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#FFFFFF")
    d.polygon(
        [(cx, size * 0.19), (cx - r * 0.86, cy - r * 0.38), (cx + r * 0.86, cy - r * 0.38)],
        fill="#FFFFFF",
    )
    hr = size * 0.045
    d.ellipse((cx - r * 0.48 - hr, cy - r * 0.18 - hr, cx - r * 0.48 + hr, cy - r * 0.18 + hr),
              fill="#BFD1FF")
    return img


def render_tray(size: int = 40) -> Image.Image:
    """Black droplet with alpha; macOS tints it as a template image."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, r = size * 0.5, size * 0.62, size * 0.27
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 255))
    d.polygon(
        [(cx, size * 0.10), (cx - r * 0.86, cy - r * 0.38), (cx + r * 0.86, cy - r * 0.38)],
        fill=(0, 0, 0, 255),
    )
    return img


def main() -> None:
    out_dir = os.path.dirname(os.path.abspath(__file__))
    ico = os.path.join(out_dir, "app.ico")
    render_app(256).save(
        ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    )
    icns = os.path.join(out_dir, "app.icns")
    render_app(1024).save(icns, format="ICNS")
    tray = os.path.join(out_dir, "tray.png")
    render_tray(40).save(tray)
    print("wrote", ico)
    print("wrote", icns)
    print("wrote", tray)


if __name__ == "__main__":
    main()
