"""Lightweight procedural portraits for promoted academy players.

These are deliberately stylised low-poly illustrations, not AI-generated
photographs. Pillow is already required by Django's ImageField support.
"""
from __future__ import annotations

import hashlib
import io
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw


SIZE = 256

SKIN_PALETTES = {
    "african": [
        ((91, 53, 38), (116, 69, 48), (145, 91, 64)),
        ((110, 66, 45), (139, 86, 58), (166, 111, 77)),
        ((76, 43, 32), (101, 59, 43), (129, 78, 57)),
        ((125, 79, 55), (151, 103, 75), (178, 128, 96)),
    ],
    "european": [
        ((177, 126, 91), (205, 157, 119), (225, 185, 148)),
        ((145, 99, 71), (180, 129, 96), (207, 160, 125)),
        ((194, 151, 117), (218, 179, 145), (235, 205, 177)),
        ((158, 112, 82), (190, 143, 108), (216, 174, 139)),
    ],
}

HAIR_COLOURS = (
    (35, 27, 25), (54, 38, 30), (78, 52, 37),
    (112, 75, 47), (150, 105, 65), (178, 132, 75),
    (105, 55, 43), (35, 35, 38),
)
SHIRT_COLOURS = (
    (35, 67, 112), (126, 35, 48), (31, 105, 79),
    (42, 43, 52), (226, 226, 218), (190, 119, 34),
    (79, 55, 119), (25, 112, 133),
)


def _mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def _polygon(draw, points, colour):
    draw.polygon(points, fill=colour)


def build_academy_portrait(seed, face_region="european"):
    """Return a deterministic 256px low-poly footballer portrait as PNG bytes."""
    digest = hashlib.sha256(str(seed).encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))
    region = face_region if face_region in SKIN_PALETTES else "european"
    shadow, base, highlight = rng.choice(SKIN_PALETTES[region])
    hair = rng.choice(HAIR_COLOURS)
    shirt = rng.choice(SHIRT_COLOURS)
    eye = rng.choice(((35, 29, 27), (48, 37, 30), (63, 48, 38)))
    bg = rng.choice(((222, 229, 235), (231, 226, 216), (216, 226, 222), (229, 220, 222)))

    image = Image.new("RGB", (SIZE, SIZE), bg)
    draw = ImageDraw.Draw(image)

    # Angular studio backdrop.
    _polygon(draw, [(0, 0), (256, 0), (256, 170), (0, 220)], _mix(bg, (255, 255, 255), 0.24))
    _polygon(draw, [(0, 256), (0, 205), (256, 145), (256, 256)], _mix(bg, (105, 123, 139), 0.12))

    # Neck and shoulders / training shirt.
    _polygon(draw, [(92, 177), (164, 177), (183, 256), (70, 256)], _mix(base, shadow, 0.25))
    _polygon(draw, [(0, 256), (19, 211), (78, 184), (111, 198), (128, 230), (147, 198), (179, 184), (237, 211), (256, 256)], shirt)
    _polygon(draw, [(19, 211), (78, 184), (111, 198), (128, 230), (75, 225)], _mix(shirt, (255, 255, 255), 0.17))
    _polygon(draw, [(237, 211), (179, 184), (147, 198), (128, 230), (183, 225)], _mix(shirt, (0, 0, 0), 0.16))
    _polygon(draw, [(105, 194), (128, 229), (151, 194), (139, 186), (117, 186)], _mix(shirt, (255, 255, 255), 0.22))

    # Neck.
    _polygon(draw, [(105, 153), (151, 153), (155, 202), (128, 220), (101, 202)], base)
    _polygon(draw, [(105, 153), (128, 169), (128, 220), (101, 202)], shadow)
    _polygon(draw, [(128, 169), (151, 153), (155, 202), (128, 220)], highlight)

    # Ears.
    draw.ellipse((63, 94, 91, 139), fill=shadow)
    draw.ellipse((165, 94, 193, 139), fill=shadow)
    draw.ellipse((69, 101, 88, 132), fill=base)
    draw.ellipse((168, 101, 187, 132), fill=base)

    # Face silhouette, with a tapered jaw.
    face = [(78, 55), (99, 36), (128, 31), (157, 36), (178, 55),
            (181, 111), (166, 151), (147, 174), (128, 182),
            (109, 174), (90, 151), (75, 111)]
    _polygon(draw, face, base)
    _polygon(draw, [(78, 55), (99, 36), (128, 31), (128, 182), (109, 174), (90, 151), (75, 111)], shadow)
    _polygon(draw, [(128, 31), (157, 36), (178, 55), (181, 111), (166, 151), (147, 174), (128, 182)], highlight)

    # Broad polygon facets make the portrait read as low-poly rather than flat.
    _polygon(draw, [(78, 76), (108, 88), (99, 126), (75, 111)], _mix(shadow, base, 0.45))
    _polygon(draw, [(178, 76), (148, 88), (157, 126), (181, 111)], _mix(base, highlight, 0.35))
    _polygon(draw, [(99, 126), (128, 111), (128, 165), (109, 174), (90, 151)], _mix(base, shadow, 0.18))
    _polygon(draw, [(157, 126), (128, 111), (128, 165), (147, 174), (166, 151)], _mix(base, highlight, 0.2))
    _polygon(draw, [(99, 88), (128, 76), (157, 88), (128, 111)], _mix(base, highlight, 0.12))

    # Brows and eyes.
    brow_y = rng.randint(91, 98)
    draw.line((91, brow_y, 115, brow_y - 3), fill=hair, width=5)
    draw.line((141, brow_y - 3, 165, brow_y), fill=hair, width=5)
    draw.ellipse((96, brow_y + 5, 115, brow_y + 14), fill=(239, 226, 207))
    draw.ellipse((141, brow_y + 5, 160, brow_y + 14), fill=(239, 226, 207))
    draw.ellipse((103, brow_y + 6, 111, brow_y + 14), fill=eye)
    draw.ellipse((148, brow_y + 6, 156, brow_y + 14), fill=eye)
    draw.ellipse((106, brow_y + 7, 109, brow_y + 10), fill=(245, 245, 238))
    draw.ellipse((151, brow_y + 7, 154, brow_y + 10), fill=(245, 245, 238))

    # Nose: small angular bridge and tip.
    _polygon(draw, [(126, 105), (119, 132), (128, 139), (136, 132)], _mix(base, shadow, 0.42))
    draw.line((119, 137, 128, 140, 137, 136), fill=shadow, width=2)

    # Mouth and optional facial hair.
    mouth_y = rng.randint(145, 151)
    draw.line((116, mouth_y, 128, mouth_y + 2, 140, mouth_y), fill=(91, 48, 46), width=3)
    if rng.random() < 0.34:
        _polygon(draw, [(107, 150), (117, 153), (128, 151), (139, 153), (149, 150),
                        (143, 164), (128, 169), (113, 164)], hair)
    elif rng.random() < 0.22:
        draw.line((113, 148, 128, 151, 143, 148), fill=hair, width=3)

    # Hair styles: short crop, swept fringe, curls or close shave.
    style = rng.randrange(4)
    if style == 0:
        _polygon(draw, [(75, 91), (73, 61), (91, 35), (116, 23), (145, 24),
                        (171, 39), (185, 66), (181, 91), (164, 72),
                        (146, 61), (128, 64), (107, 59), (91, 74)], hair)
        _polygon(draw, [(75, 91), (73, 61), (91, 35), (116, 23), (128, 27),
                        (128, 64), (107, 59), (91, 74)], _mix(hair, (255, 255, 255), 0.12))
    elif style == 1:
        _polygon(draw, [(75, 91), (75, 59), (96, 34), (125, 25), (156, 37),
                        (181, 61), (181, 88), (161, 67), (139, 57),
                        (117, 64), (96, 58)], hair)
        _polygon(draw, [(92, 58), (111, 48), (139, 50), (161, 67),
                        (145, 76), (119, 69), (99, 75)], _mix(hair, (255, 255, 255), 0.16))
    elif style == 2:
        for x, y in ((83, 57), (96, 39), (113, 30), (132, 27), (151, 34), (169, 48), (179, 66)):
            radius = rng.randint(11, 16)
            draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=hair)
        _polygon(draw, [(74, 76), (91, 57), (104, 66), (91, 91), (77, 103)], hair)
        _polygon(draw, [(182, 76), (165, 57), (152, 66), (165, 91), (179, 103)], hair)
    else:
        _polygon(draw, [(77, 79), (82, 49), (103, 32), (128, 27),
                        (153, 32), (174, 49), (179, 79), (157, 65),
                        (128, 59), (99, 65)], hair)

    # Small geometric highlight on the shirt and a subtle frame.
    draw.line((128, 233, 128, 256), fill=_mix(shirt, (255, 255, 255), 0.24), width=2)

    output = io.BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()


def save_academy_player_portrait(player, face_region=None):
    """Generate and attach a portrait once, when an academy player is promoted."""
    if player.image:
        return player.image.name

    image_bytes = build_academy_portrait(
        seed=f"academy-player:{player.pk}:{player.full_name}",
        face_region=face_region or "european",
    )
    player.image.save(
        f"academy_player_{player.pk}.png",
        ContentFile(image_bytes),
        save=False,
    )
    player.save(update_fields=("image",))
    return player.image.name
