"""The badges' Mobile app pack, from the Twist badges gallery (the twist-badges folder,
https://twist-badges.netlify.app): for each badge in docs/rewards.md it copies
  intro and idle-loop video with a clear background (HEVC MOV for Safari and iOS,
  VP9 WebM for Chrome, Firefox and Android), their sound (M4A),
  the haptic timeline (JSON) and the transparent stills, earned and gold (PNG)
into assets/badges/mobile/<id>/, named by the badge's id, and makes the small stills
the app shows in lists from them: assets/badges/stills/<id>.png and <id>.gold.png,
trimmed to the badge and 330 px square. The player plays the video and sound in the
badge's sheet and uses the stills everywhere else (pages/player/build.mjs).
  twist/.venv/bin/python twist/assets/tools/badge-mobile-pack.py [path to twist-badges]
then rebuild pages/player and pages/rewards."""
import json, re, shutil, sys
from pathlib import Path
from PIL import Image

T = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else T.parents[1] / "twist-badges"
OUT, STILLS = T / "assets" / "badges" / "mobile", T / "assets" / "badges" / "stills"
FILES = {  # gallery file suffix -> name in the pack folder
    "badge-intro-alpha.mov": "intro.mov", "badge-idle-loop-alpha.mov": "idle.mov",
    "badge-intro-alpha.webm": "intro.webm", "badge-idle-loop-alpha.webm": "idle.webm",
    "badge-intro-sound.m4a": "intro.m4a", "badge-idle-loop-sound.m4a": "idle.m4a",
    "badge-haptics.json": "haptics.json", "badge-clear.png": "clear.png", "badge-gold.png": "gold.png",
}
slug = lambda s: re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", s.lower()))


def small(src: Path, dst: Path, size=330):
    im = Image.open(src).convert("RGBA")
    box = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(box)
    side = max(im.size) + 4
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq.resize((size, size), Image.LANCZOS).save(dst, optimize=True)


if __name__ == "__main__":
    manifest = json.loads((SRC / "badges" / "manifest.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for b in manifest["badges"]:
        gid, bid = b["id"], slug(b["title"])
        dst = OUT / bid
        dst.mkdir(exist_ok=True)
        for old in ("intro.mp4", "idle.mp4"):  # the opaque H.264 video of earlier packs
            (dst / old).unlink(missing_ok=True)
        for suffix, name in FILES.items():
            f = SRC / "badges" / gid / f"{gid}-{suffix}"
            if not f.exists():
                sys.exit(f"missing {f}: export the badge and run scripts/badge-stills.py in twist-badges")
            shutil.copyfile(f, dst / name)
        small(dst / "clear.png", STILLS / f"{bid}.png")
        small(dst / "gold.png", STILLS / f"{bid}.gold.png")
        done.append(bid)
    print(f"{len(done)} badges: {OUT.relative_to(T)} and {STILLS.relative_to(T)}")
