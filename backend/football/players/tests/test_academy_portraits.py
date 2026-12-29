from io import BytesIO

from django.test import SimpleTestCase
from PIL import Image

from players.portraits import build_academy_portrait


class AcademyPortraitTests(SimpleTestCase):
    def test_portrait_is_a_256px_png(self):
        portrait = build_academy_portrait("test-player-1", "african")

        with Image.open(BytesIO(portrait)) as image:
            self.assertEqual(image.format, "PNG")
            self.assertEqual(image.size, (256, 256))

    def test_same_player_seed_produces_same_portrait(self):
        first = build_academy_portrait("test-player-2", "european")
        second = build_academy_portrait("test-player-2", "european")

        self.assertEqual(first, second)

    def test_unknown_region_falls_back_to_european_palette(self):
        fallback = build_academy_portrait("test-player-3", "unknown")
        european = build_academy_portrait("test-player-3", "european")

        self.assertEqual(fallback, european)
