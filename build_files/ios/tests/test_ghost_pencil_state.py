#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class GhostPencilStateTests(unittest.TestCase):
    def test_pencil_state_starts_with_the_touch(self) -> None:
        source = WINDOW_SOURCE.read_text()
        touch_overrides = source[source.index("/* Override touch methods to capture") :]
        began = touch_overrides[
            touch_overrides.index("- (void)touchesBegan:") : touch_overrides.index(
                "- (void)touchesMoved:"
            )
        ]

        self.assertIn("current_pencil_touch = touch;", began)
        self.assertIn("[self updateTabletDataFromTouch:touch];", began)
        self.assertLess(
            began.index("[self updateTabletDataFromTouch:touch];"),
            began.index("[super touchesBegan:touches withEvent:event];"),
        )

    def test_pencil_motion_only_updates_the_tracked_touch(self) -> None:
        source = WINDOW_SOURCE.read_text()
        touch_overrides = source[source.index("/* Override touch methods to capture") :]
        moved = touch_overrides[
            touch_overrides.index("- (void)touchesMoved:") : touch_overrides.index(
                "- (void)touchesEnded:"
            )
        ]

        self.assertIn("touch == current_pencil_touch", moved)
        self.assertIn("coalescedTouchesForTouch:touch", moved)
        self.assertLess(
            moved.index("[self updateTabletDataFromTouch:"),
            moved.index("[super touchesMoved:touches withEvent:event];"),
        )

    def test_pressure_is_bounded_and_unrelated_touches_do_not_clear_pencil_state(self) -> None:
        source = WINDOW_SOURCE.read_text()

        self.assertIn("maximumPossibleForce > 0.0", source)
        self.assertIn("std::clamp", source)
        self.assertGreaterEqual(source.count("[touches containsObject:current_pencil_touch]"), 2)
        self.assertGreaterEqual(source.count("[self resetTabletData]"), 2)


if __name__ == "__main__":
    unittest.main()
