#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
WINDOW_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_WindowIOS.mm"


class IOSLiveTextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = WINDOW_SOURCE.read_text()

    def test_editing_change_synchronizes_before_keyboard_closes(self) -> None:
        handler = self.source[
            self.source.rindex("- (void)handleKeyboardEditChange:") :
            self.source.rindex("- (void)handleKeyboardEditBegin:")
        ]
        self.assertIn("syncNativeTextToBlender:sender.text", handler)

    def test_full_native_value_replaces_active_blender_buffer_as_utf8(self) -> None:
        helper = self.source[
            self.source.rindex("- (void)syncNativeTextToBlender:") :
            self.source.rindex("- (void)handleKeyboardEditChange:")
        ]
        self.assertIn("GHOST_kKeyLeftControl down:true", helper)
        self.assertIn("GHOST_kKeyA down:true", helper)
        self.assertIn("GHOST_kKeyUnknown down:true utf8:utf8", helper)
        self.assertIn("codepoint_size = 4", helper)
        self.assertIn("onscreen_keyboard_active", helper)


if __name__ == "__main__":
    unittest.main()
