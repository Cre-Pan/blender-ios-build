#!/usr/bin/env python3

import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile


REPOSITORY = Path(__file__).resolve().parents[3]
POLICY_PATH = REPOSITORY / "scripts" / "modules" / "_bpy_internal" / "platform" / "ios.py"
LEGACY_INSTALLER = REPOSITORY / "scripts" / "startup" / "bl_operators" / "userpref.py"
EXTENSION_INSTALLER = REPOSITORY / "scripts" / "addons_core" / "bl_pkg" / "bl_extension_ops.py"
EXTENSION_UI = REPOSITORY / "scripts" / "addons_core" / "bl_pkg" / "bl_extension_ui.py"

SPEC = importlib.util.spec_from_file_location("blender_ios_addon_policy", POLICY_PATH)
POLICY = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(POLICY)


class IOSAddonPolicyTests(unittest.TestCase):
    def make_archive(self, members: tuple[str, ...]) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        filepath = Path(directory.name) / "addon.zip"
        with zipfile.ZipFile(filepath, "w") as archive:
            for member in members:
                archive.writestr(member, b"fixture")
        return filepath

    def test_python_only_addon_is_accepted(self) -> None:
        archive = self.make_archive(("example/__init__.py", "example/operators.py"))
        self.assertEqual(POLICY.archive_native_code_members(str(archive)), ())

    def test_pure_python_wheel_is_accepted(self) -> None:
        archive = self.make_archive(("wheels/example-1.0-py3-none-any.whl",))
        self.assertEqual(POLICY.archive_native_code_members(str(archive)), ())

    def test_native_modules_and_wheels_are_rejected(self) -> None:
        archive = self.make_archive(
            (
                "example/native.cpython-313-ios.so",
                "wheels/example-1.0-cp313-cp313-ios_18_0_arm64.whl",
                "Frameworks/Example.framework/Example",
            )
        )
        unsupported = POLICY.archive_native_code_members(str(archive))
        self.assertEqual(len(unsupported), 3)
        self.assertIn("Python-only", POLICY.archive_native_code_message(str(archive)))

    def test_both_install_paths_apply_the_ios_policy(self) -> None:
        for source in (LEGACY_INSTALLER, EXTENSION_INSTALLER):
            contents = source.read_text()
            self.assertIn('sys.platform == "ios"', contents)
            self.assertIn("archive_native_code_message", contents)

    def test_preferences_explain_the_ios_install_boundary(self) -> None:
        contents = EXTENSION_UI.read_text()
        self.assertIn('sys.platform != "ios"', contents)
        self.assertIn("iPad supports Python-only add-ons and extensions", contents)
        self.assertIn("Blender's Documents folder in Files", contents)


if __name__ == "__main__":
    unittest.main()
