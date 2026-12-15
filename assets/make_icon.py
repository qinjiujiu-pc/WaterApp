"""Generate assets/app.ico (run once after changing the icon design)."""
import os

from PIL import Image, ImageDraw

SIZE = 256


def main() -> None:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), radius=56, fill="#4F7CFF")
    # soft highlight
    d.ellipse((30, 24, 190, 170), fill="#6C93FF")
    d.rounded_rectangle((14, 14, SIZE - 14, SIZE - 14), radius=52, outline="#4F7CFF", width=12)
    # water drop
    cx, cy, r = SIZE * 0.5, SIZE * 0.60, SIZE * 0.235
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#FFFFFF")
    d.polygon(
        [(cx, SIZE * 0.19), (cx - r * 0.86, cy - r * 0.38), (cx + r * 0.86, cy - r * 0.38)],
        fill="#FFFFFF",
    )
    hr = SIZE * 0.045
    d.ellipse((cx - r * 0.48 - hr, cy - r * 0.18 - hr, cx - r * 0.48 + hr, cy - r * 0.18 + hr),
              fill="#BFD1FF")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.ico")
    img.save(out, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("wrote", out)


if __name__ == "__main__":
    main()
