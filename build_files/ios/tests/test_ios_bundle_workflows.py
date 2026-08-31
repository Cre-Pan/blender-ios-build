#!/usr/bin/env python3

from pathlib import Path
import plistlib
import sys
import tempfile
import unittest


IOS_DIR = Path(__file__).resolve().parents[1]
if str(IOS_DIR) not in sys.path:
    sys.path.insert(0, str(IOS_DIR))

from package_sideload_ipa import REQUIRED_SCRIPT_RESOURCES, workflow_findings


class IOSBundleWorkflowTests(unittest.TestCase):
    def make_bundle(self, root: Path, *, complete: bool) -> Path:
        bundle = root / "Blender.app"
        bundle.mkdir()
        with (bundle / "Info.plist").open("wb") as handle:
            plistlib.dump(
                {
                    "UIFileSharingEnabled": complete,
                    "LSSupportsOpeningDocumentsInPlace": complete,
                },
                handle,
            )

        if complete:
            for resource in REQUIRED_SCRIPT_RESOURCES:
                path = bundle / "Assets" / "5.2" / resource
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# fixture\n")
        return bundle

    def test_complete_file_and_addon_workflow_resources_pass(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            bundle = self.make_bundle(Path(directory), complete=True)
            self.assertEqual(workflow_findings(bundle), [])

    def test_missing_workflow_resources_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            bundle = self.make_bundle(Path(directory), complete=False)
            findings = workflow_findings(bundle)

        self.assertIn("UIFileSharingEnabled", findings[0])
        self.assertTrue(any("io_scene_gltf2" in finding for finding in findings))
        self.assertTrue(any("platform/ios.py" in finding for finding in findings))


if __name__ == "__main__":
    unittest.main()
