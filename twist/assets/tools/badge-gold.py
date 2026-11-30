"""The gold look of each badge still (docs/rewards.md: a badge turns gold when
every skill behind it is at Remembers it). Reads assets/badges/stills/<id>.png,
writes assets/badges/stills/<id>.gold.png: the same picture mapped onto a gold
ramp, with its transparency kept, so earned and gold always match in shape.
Run after assets/tools/badge-stills.cjs:
  twist/.venv/bin/python twist/assets/tools/badge-gold.py
then rebuild pages/player and pages/rewards."""
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance

STILLS = Path(__file__).resolve().parent.parent / "badges" / "stills"


def gold(src: Path, dst: Path) -> None:
    im = Image.open(src).convert("RGBA")
    alpha = im.split()[3]
    gray = ImageEnhance.Contrast(ImageOps.grayscale(im.convert("RGB"))).enhance(1.25)
    out = ImageOps.colorize(gray, black="#3d2200", mid="#e2a114", white="#fff5c4", blackpoint=8, whitepoint=245, midpoint=120)
    out = ImageEnhance.Color(out).enhance(1.1)
    out.putalpha(alpha)
    out.save(dst, optimize=True)


if __name__ == "__main__":
    n = 0
    for p in sorted(STILLS.glob("*.png")):
        if p.name.endswith(".gold.png"):
            continue
        gold(p, p.with_name(p.stem + ".gold.png"))
        n += 1
    print(f"{n} gold stills in {STILLS}")
