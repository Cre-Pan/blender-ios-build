#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"
KEYCONFIG_SOURCE = REPOSITORY / "scripts" / "presets" / "keyconfig" / "Blender.py"


class GhostPencilSqueezeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_squeeze_holds_tab_between_begin_and_end(self) -> None:
        handler = self.source[
            self.source.index("didReceiveSqueeze:") : self.source.index("- (void)beginFrame")
        ]

        self.assertIn("UIPencilInteractionPhaseBegan", handler)
        self.assertIn("UIPencilInteractionPhaseEnded", handler)
        self.assertIn("UIPencilInteractionPhaseCancelled", handler)
        self.assertIn("pencil_squeeze_tab_down", handler)

    def test_squeeze_emits_one_tab_press(self) -> None:
        handler = self.source[
            self.source.index("didReceiveSqueeze:") : self.source.index("- (void)beginFrame")
        ]

        self.assertEqual(handler.count("GHOST_kKeyTab down:true"), 1)
        self.assertEqual(handler.count("GHOST_kKeyTab down:false"), 1)

    def test_four_finger_tap_is_a_tab_fallback(self) -> None:
        handler = self.source[
            self.source.rindex("- (void)handleTap4F:") : self.source.rindex("- (void)handlePan:")
        ]

        self.assertIn("GHOST_kKeyTab down:true", handler)
        self.assertIn("GHOST_kKeyTab down:false", handler)
        self.assertNotIn("GHOST_kEventFourFingerTap", handler)

    def test_three_finger_tap_uses_fingers_only(self) -> None:
        self.assertIn(
            "tap3f_gesture_recognizer.allowedTouchTypes = @[@(UITouchTypeDirect)];",
            self.source,
        )

    def test_pencil_double_tap_opens_tab_menu(self) -> None:
        handler = self.source[
            self.source.rindex("- (void)pencilInteractionDidTap:") :
            self.source.rindex("didReceiveSqueeze:")
        ]
        self.assertIn("GHOST_kKeyTab down:true", handler)
        self.assertIn("GHOST_kKeyTab down:false", handler)

    def test_ipad_tab_is_mapped_to_the_mode_pie(self) -> None:
        source = KEYCONFIG_SOURCE.read_text()
        self.assertIn(
            "use_v3d_tab_menu=((platform == 'ios') or kc_prefs.use_v3d_tab_menu)",
            source,
        )


if __name__ == "__main__":
    unittest.main()
