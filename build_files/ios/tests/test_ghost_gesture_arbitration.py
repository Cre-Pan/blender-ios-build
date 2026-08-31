#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class GhostGestureArbitrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_pan_and_pinch_can_be_queried_in_either_order(self) -> None:
        delegate = self.source[
            self.source.rindex("shouldRecognizeSimultaneouslyWithGestureRecognizer:") :
            self.source.rindex("- (void)updateTabletDataFromTouch:")
        ]

        self.assertIn(
            "gestureRecognizer == pan2f_gesture_recognizer &&\n"
            "       otherGestureRecognizer == zoom_gesture_recognizer",
            delegate,
        )
        self.assertIn(
            "gestureRecognizer == zoom_gesture_recognizer &&\n"
            "       otherGestureRecognizer == pan2f_gesture_recognizer",
            delegate,
        )

    def test_command_taps_wait_for_navigation_to_fail(self) -> None:
        registration = self.source[
            self.source.rindex("- (void)registerGestureRecognizers") :
            self.source.rindex("- (void)generateUserInputEvents:")
        ]

        for tap, navigation in (
            ("tap2f_gesture_recognizer", "pan2f_gesture_recognizer"),
            ("tap2f_gesture_recognizer", "zoom_gesture_recognizer"),
            ("tap3f_gesture_recognizer", "pan3f_gesture_recognizer"),
        ):
            self.assertIn(
                f"[{tap} requireGestureRecognizerToFail:{navigation}];",
                registration,
            )

    def test_two_finger_pan_and_pinch_are_classified_exclusively(self) -> None:
        pan = self.source[
            self.source.rindex("- (void)handlePan2f:") :
            self.source.rindex("- (void)handlePan3f:")
        ]
        zoom = self.source[
            self.source.rindex("- (void)handleZoom:") :
            self.source.rindex("- (void)pencilInteractionDidTap:")
        ]

        self.assertIn("TwoFingerNavigationUndecided", pan)
        self.assertIn("TwoFingerNavigationPinch", pan)
        self.assertIn("TwoFingerNavigationPan", pan)
        self.assertIn("two_finger_navigation_mode == TwoFingerNavigationPan", pan)
        self.assertIn("two_finger_navigation_mode == TwoFingerNavigationPinch", zoom)


if __name__ == "__main__":
    unittest.main()
