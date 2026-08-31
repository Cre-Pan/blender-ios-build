#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class GhostPencilSqueezeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_squeeze_waits_for_the_completed_phase(self) -> None:
        handler = self.source[
            self.source.index("didReceiveSqueeze:") : self.source.index("- (void)beginFrame")
        ]

        self.assertIn("UIPencilInteractionPhaseEnded", handler)

    def test_squeeze_emits_one_tab_press(self) -> None:
        handler = self.source[
            self.source.index("didReceiveSqueeze:") : self.source.index("- (void)beginFrame")
        ]

        self.assertEqual(handler.count("GHOST_kKeyTab down:true"), 1)
        self.assertEqual(handler.count("GHOST_kKeyTab down:false"), 1)

    def test_three_finger_tap_is_a_tab_fallback(self) -> None:
        handler = self.source[
            self.source.rindex("- (void)handleTap3F:") : self.source.rindex("- (void)handleTap4F:")
        ]

        self.assertIn("GHOST_kKeyTab down:true", handler)
        self.assertIn("GHOST_kKeyTab down:false", handler)
        self.assertNotIn("GHOST_kEventThreeFingerTap", handler)

    def test_three_finger_tap_uses_fingers_only(self) -> None:
        self.assertIn(
            "tap3f_gesture_recognizer.allowedTouchTypes = @[@(UITouchTypeDirect)];",
            self.source,
        )


if __name__ == "__main__":
    unittest.main()
