#!/usr/bin/env python3

from pathlib import Path
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
SYSTEM_SOURCE = REPOSITORY / "intern" / "ghost" / "intern" / "GHOST_SystemIOS.mm"
WM_SOURCE = (
    REPOSITORY / "source" / "blender" / "windowmanager" / "intern" / "wm_init_exit.cc"
)
DNA_SOURCE = REPOSITORY / "source" / "blender" / "makesdna" / "DNA_userdef_types.h"
RNA_SOURCE = REPOSITORY / "source" / "blender" / "makesrna" / "intern" / "rna_userdef.cc"
PREFERENCES_UI = REPOSITORY / "scripts" / "startup" / "bl_ui" / "space_userpref.py"


class IOSPreferencesPersistenceTests(unittest.TestCase):
    def test_background_transition_flushes_dirty_preferences(self) -> None:
        system = SYSTEM_SOURCE.read_text()
        wm = WM_SOURCE.read_text()
        self.assertIn("sceneDidEnterBackground", system)
        self.assertIn("blender::WM_iOS_save_user_preferences();", system)
        self.assertIn("void WM_iOS_save_user_preferences()", wm)
        self.assertIn("BKE_blendfile_userdef_write_all(nullptr)", wm)
        self.assertIn("U.runtime.is_dirty", wm)

    def test_ipad_preferences_section_exposes_gestures_and_save_controls(self) -> None:
        self.assertIn("USER_SECTION_IPAD", DNA_SOURCE.read_text())
        self.assertIn('"IPAD", 0, "iPad"', RNA_SOURCE.read_text())
        ui = PREFERENCES_UI.read_text()
        self.assertIn('bl_context = "ipad"', ui)
        self.assertIn('row.operator("wm.save_userpref"', ui)
        self.assertIn('row.operator("wm.save_homefile"', ui)
        self.assertIn('layout.prop(prefs.system, "use_online_access"', ui)


if __name__ == "__main__":
    unittest.main()
