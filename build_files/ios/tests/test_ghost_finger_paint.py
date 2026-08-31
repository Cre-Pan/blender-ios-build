#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
GHOST_TYPES = REPOSITORY / "intern" / "ghost" / "GHOST_Types.hh"
BUTTON_EVENT = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_EventButton.hh"
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"
WM_TYPES = REPOSITORY / "source" / "blender" / "windowmanager" / "WM_types.hh"
WM_EVENTS = (
    REPOSITORY / "source" / "blender" / "windowmanager" / "intern" / "wm_event_system.cc"
)
GP_DRAW = (
    REPOSITORY
    / "source"
    / "blender"
    / "editors"
    / "sculpt_paint"
    / "grease_pencil"
    / "draw_ops.cc"
)


class GhostFingerPaintTests(unittest.TestCase):
    def test_button_event_carries_pointer_source(self) -> None:
        types = GHOST_TYPES.read_text()
        event = BUTTON_EVENT.read_text()

        self.assertIn("GHOST_kPointerSourceTouch", types)
        self.assertIn("GHOST_TPointerSource pointer_source", types)
        self.assertIn("GHOST_TPointerSource pointer_source = GHOST_kPointerSourceUnknown", event)

    def test_ios_marks_direct_touches_without_disabling_ui_gestures(self) -> None:
        source = WINDOW_SOURCE.read_text()

        self.assertIn("pointerSourceFromTouchType", source)
        self.assertIn("UITouchTypeDirect", source)
        self.assertIn("GHOST_kPointerSourceTouch", source)
        self.assertIn("pan_gesture_recognizer.allowedTouchTypes", source)

    def test_window_manager_exposes_touch_flag(self) -> None:
        self.assertIn("WM_EVENT_IS_TOUCH", WM_TYPES.read_text())
        events = WM_EVENTS.read_text()
        self.assertIn("bd->pointer_source == GHOST_kPointerSourceTouch", events)
        self.assertIn("event.flag |= WM_EVENT_IS_TOUCH", events)

    def test_grease_pencil_passes_finger_input_through(self) -> None:
        source = GP_DRAW.read_text()
        invoke = source[
            source.index("static wmOperatorStatus grease_pencil_brush_stroke_invoke") :
            source.index("static wmOperatorStatus grease_pencil_brush_stroke_modal")
        ]

        self.assertIn("event->flag & WM_EVENT_IS_TOUCH", invoke)
        self.assertIn("OPERATOR_CANCELLED | OPERATOR_PASS_THROUGH", invoke)


if __name__ == "__main__":
    unittest.main()
