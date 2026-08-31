#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class IOSPointerCursorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_native_pointer_interaction_tracks_blender_cursor_shape(self) -> None:
        self.assertIn("UIPointerInteractionDelegate", self.source)
        self.assertIn("initWithDelegate:self", self.source)
        self.assertIn("styleForRegion:", self.source)
        self.assertIn("GHOST_kStandardCursorText", self.source)
        self.assertIn("GHOST_kStandardCursorHorizontalSplit", self.source)
        self.assertIn("GHOST_kStandardCursorVerticalSplit", self.source)
        self.assertIn("beamWithPreferredLength", self.source)

    def test_ghost_cursor_calls_invalidate_native_pointer(self) -> None:
        self.assertIn("[pointer_interaction invalidate];", self.source)
        cursor = self.source[self.source.rindex("#pragma mark Cursor handling") :]
        self.assertIn("setPointerCursorShape:shape", cursor)
        self.assertIn("setPointerCursorVisible:visible", cursor)


if __name__ == "__main__":
    unittest.main()
