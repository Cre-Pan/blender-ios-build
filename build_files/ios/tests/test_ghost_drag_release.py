#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class GhostDragReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_pan_recognizer_caches_the_last_physical_touch(self) -> None:
        recognizer = self.source[
            self.source.index("@interface GHOSTUIPanGestureRecognizer") :
            self.source.index("@interface GHOSTUIHoverGestureRecognizer")
        ]

        self.assertIn("CGPoint last_touch_point;", recognizer)
        self.assertIn("coalescedTouchesForTouch", recognizer)
        self.assertIn("- (void)touchesMoved:", recognizer)
        self.assertIn("- (void)touchesEnded:", recognizer)
        self.assertLess(
            recognizer.index("[self cacheLastTouchPoint:[touches anyObject] withEvent:event];\n  [super touchesEnded"),
            recognizer.index("[super touchesEnded"),
        )

    def test_release_moves_to_cached_coordinate_before_button_up(self) -> None:
        handler = self.source[
            self.source.rindex("- (void)handlePan:") :
            self.source.rindex("- (void)handlePan2f:")
        ]
        terminal = handler[handler.index("/* Mouse release for pan. */") :]

        self.assertLess(terminal.index("CURSOR_MOVE"), terminal.index("LEFT_BUTTON_UP"))
        self.assertIn("getScaledTouchPoint", handler)


if __name__ == "__main__":
    unittest.main()
