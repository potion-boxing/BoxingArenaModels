"""Back-slot COM3D2 menus. The named bone anchors the matching Core geometry."""

from io import BytesIO
from struct import pack

from PIL import Image, ImageDraw


def text(value):
    data = value.encode("utf8")
    n = len(data)
    prefix = bytearray()
    while n >= 128:
        prefix.append(128 | (n & 127))
        n >>= 7
    return bytes(prefix) + bytes([n]) + data


def menu(key, title):
    category = "accsenaka"
    rows = [
        ("name", title),
        ("category", category),
        ("priority", "931"),
        ("icons", key + "_i.tex"),
        ("additem", key + ".model", "accSenaka"),
        ("end",),
    ]
    body = b"".join(bytes([len(r)]) + b"".join(map(text, r)) for r in rows) + b"\0"
    return (
        text("CM3D2_MENU")
        + pack("<i", 1000)
        + text(key + ".txt")
        + text(title)
        + text(category)
        + text("Skyline Boxing | potion-boxing | SkylineCore required")
        + pack("<i", len(body))
        + body
    )


def model(key):
    # Keep the item selectable in both hosts without duplicating the venue textures.
    bone = key + "_anchor"
    data = (
        text("CM3D2_MESH")
        + pack("<i", 1000)
        + text(key)
        + text(bone)
        + pack("<i", 2)
        + text("Bip01 Spine1a")
        + b"\0"
        + text(bone)
        + b"\0"
        + pack("<ii", -1, 0)
        + pack("<7f", 0, 0, 0, 0, 0, 0, 1) * 2
        + pack("<iii", 3, 1, 1)
        + text(bone)
        + pack("<16f", *([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]))
    )
    data += b"".join(pack("<8f", x, y, 0, 0, 0, 1, 0, 0) for x, y in [(0, 0), (0.0001, 0), (0, 0.0001)])
    data += pack("<i", 0) + pack("<4H4f", 0, 0, 0, 0, 1, 0, 0, 0) * 3 + pack("<i3Hi", 3, 0, 1, 2, 1)
    return (
        data
        + text("potion-boxing")
        + text("CM3D2/Toony_Lighted")
        + text("CM3D2__Toony_Lighted")
        + text("col")
        + text("_Color")
        + pack("<4f", 0, 0, 0, 1)
        + text("end")
        + text("end")
    )


def icon(key, kind):
    image = Image.new("RGB", (80, 80), "#101828")
    d = ImageDraw.Draw(image)
    if kind == "training":
        # Two practice rings, seen from above.
        for x in (6, 42):
            d.rectangle((x, 24, x + 31, 55), fill="#537393", outline="white", width=2)
            d.rectangle((x + 4, 28, x + 27, 51), outline="#d0ecff", width=2)
            d.rectangle((x, 24, x + 6, 30), fill="#ff4959")
            d.rectangle((x + 25, 49, x + 31, 55), fill="#409cff")
    elif kind == "weighin":
        for row in range(3):
            for col in range(6):
                x, y = 10 + col * 10, 11 + row * 10
                d.rectangle((x, y, x + 9, y + 9), fill=("#e3edf6", "#38516d")[(row + col) % 2])
        d.rounded_rectangle((20, 45, 60, 69), radius=5, fill="#e3edf6")
        d.rectangle((30, 49, 50, 56), fill="#14283b")
        d.line((35, 53, 45, 53), fill="#4dfad8", width=2)
    elif kind != "ring":
        for side in (8, 60):
            d.rectangle((side, 12, side + 12, 62), fill="#4979b9")
        d.rectangle((8, 11, 72, 20), fill="#b6d5ff")
    if kind in ("ring", "arena"):
        for x in (16, 62):
            d.rectangle((x, 32, x + 4, 65), fill="white")
        for i, color in enumerate(("#ff4959", "white", "white", "#409cff")):
            d.line((20, 35 + i * 7, 62, 35 + i * 7), fill=color, width=3)
        d.rectangle((12, 62, 70, 68), fill="#f1f4ff")
    stream = BytesIO()
    image.save(stream, format="PNG")
    png = stream.getvalue()
    return (
        text("CM3D2_TEX")
        + pack("<i", 1010)
        + text("Assets/texture/" + key + "_i.png")
        + pack("<4i", 80, 80, 5, len(png))
        + png
    )


def generate(folder):
    folder.mkdir(exist_ok=True)
    result = {}
    for kind, label in (
        ("ring", "Ring"),
        ("venue", "Arena without ring"),
        ("arena", "Arena with ring"),
        ("training", "Training Room"),
        ("weighin", "Weigh-In"),
    ):
        key = "skyline_boxing_" + kind
        for suffix, data in [
            (".menu", menu(key, "Skyline - " + label)),
            (".model", model(key)),
            ("_i.tex", icon(key, kind)),
        ]:
            path = folder / (key + suffix)
            path.write_bytes(data)
            result["Mod/SkylineBoxing/" + path.name] = path
    return result
