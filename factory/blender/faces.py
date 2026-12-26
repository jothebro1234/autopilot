"""Draw our own Roblox-style face decals (transparent PNGs), one per expression."""
import pathlib
from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).parent / "faces"
S = 512
INK = (20, 20, 24, 255)


def base():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def eyes(d, kind="dot", y=210):
    for x in (180, 332):
        if kind == "dot":
            d.ellipse([x - 26, y - 40, x + 26, y + 40], fill=INK)
            d.ellipse([x - 10, y - 30, x + 6, y - 10], fill=(255, 255, 255, 255))
        elif kind == "wide":
            d.ellipse([x - 44, y - 50, x + 44, y + 50], fill=(255, 255, 255, 255), outline=INK, width=10)
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=INK)
        elif kind == "happy":
            d.arc([x - 36, y - 26, x + 36, y + 34], 200, 340, fill=INK, width=16)
        elif kind == "closed":
            d.line([x - 34, y, x + 34, y], fill=INK, width=14)
        elif kind == "half":
            d.ellipse([x - 26, y - 30, x + 26, y + 40], fill=INK)
            d.rectangle([x - 34, y - 40, x + 34, y + 2], fill=(0, 0, 0, 0))
            d.line([x - 34, y + 2, x + 34, y + 2], fill=INK, width=10)


def brows(d, kind, y=140):
    if kind == "angry":
        d.line([140, y - 10, 220, y + 22], fill=INK, width=16); d.line([372, y - 10, 292, y + 22], fill=INK, width=16)
    elif kind == "sad":
        d.line([140, y + 20, 220, y - 6], fill=INK, width=14); d.line([372, y + 20, 292, y - 6], fill=INK, width=14)
    elif kind == "up":
        d.arc([140, y - 40, 220, y + 10], 200, 340, fill=INK, width=12); d.arc([292, y - 40, 372, y + 10], 200, 340, fill=INK, width=12)
    elif kind == "smug":
        d.line([140, y + 6, 220, y + 6], fill=INK, width=12); d.line([292, y - 14, 372, y - 2], fill=INK, width=12)


def mouth(d, kind):
    if kind == "smile":
        d.arc([170, 260, 342, 380], 20, 160, fill=INK, width=16)
    elif kind == "grin":
        d.chord([160, 270, 352, 400], 0, 180, fill=INK)
        d.chord([190, 270, 322, 320], 0, 180, fill=(255, 255, 255, 255))
    elif kind == "laugh":
        d.chord([150, 260, 362, 430], 0, 180, fill=INK)
        d.ellipse([215, 350, 297, 420], fill=(239, 68, 68, 255))
    elif kind == "o":
        d.ellipse([216, 300, 296, 400], fill=INK)
    elif kind == "frown":
        d.arc([180, 330, 332, 430], 200, 340, fill=INK, width=16)
    elif kind == "flat":
        d.line([196, 350, 316, 350], fill=INK, width=14)
    elif kind == "smirk":
        d.arc([200, 270, 360, 380], 20, 120, fill=INK, width=16)
    elif kind == "wobble":
        pts = [(186 + i * 14, 360 + (10 if i % 2 else -10)) for i in range(11)]
        d.line(pts, fill=INK, width=12)
    elif kind == "talk":
        d.chord([196, 300, 316, 390], 0, 180, fill=INK)


FACES = {
    "neutral": ("dot", None, "smile"),
    "talk":    ("dot", None, "talk"),
    "happy":   ("happy", None, "grin"),
    "laugh":   ("closed", "up", "laugh"),
    "shock":   ("wide", "up", "o"),
    "scared":  ("wide", "sad", "wobble"),
    "sad":     ("dot", "sad", "frown"),
    "angry":   ("dot", "angry", "frown"),
    "smug":    ("half", "smug", "smirk"),
    "blank":   ("dot", None, "flat"),
}


def draw_all():
    OUT.mkdir(exist_ok=True)
    for name, (e, b, m) in FACES.items():
        im, d = base()
        eyes(d, e)
        if b:
            brows(d, b)
        mouth(d, m)
        if name == "sad":
            d.ellipse([196, 260, 220, 300], fill=(96, 165, 250, 255))
        if name in ("happy", "laugh"):
            for x in (120, 392):
                d.ellipse([x - 34, 280, x + 34, 316], fill=(244, 114, 182, 120))
        im.save(OUT / f"{name}.png")
    im, d = base()                       # the mystery creature: two glowing eyes, nothing else
    from PIL import ImageFilter
    for x in (180, 332):
        d.ellipse([x - 60, 150, x + 60, 270], fill=(253, 224, 71, 150))
    im = im.filter(ImageFilter.GaussianBlur(22))
    d = ImageDraw.Draw(im)
    for x in (180, 332):
        d.ellipse([x - 34, 178, x + 34, 242], fill=(255, 251, 200, 255))
    im.save(OUT / "glow.png")
    return list(FACES) + ["glow"]


if __name__ == "__main__":
    print(draw_all())
