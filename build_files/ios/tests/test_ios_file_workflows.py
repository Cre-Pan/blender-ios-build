#!/usr/bin/env python3

from pathlib import Path
import plistlib
import unittest


REPOSITORY = Path(__file__).resolve().parents[3]
APPDIR_SOURCE = REPOSITORY / "source" / "blender" / "blenkernel" / "intern" / "appdir.cc"
INFO_PLIST = REPOSITORY / "release" / "ios" / "Blender.app" / "Info.plist"


class IOSFileWorkflowTests(unittest.TestCase):
    def test_default_file_browser_location_is_the_shared_documents_directory(self) -> None:
        source = APPDIR_SOURCE.read_text()
        default_folder = source[
            source.index("const char *BKE_appdir_folder_default()") :
            source.index("const char *BKE_appdir_folder_root()")
        ]

        self.assertIn("WITH_APPLE_CROSSPLATFORM", default_folder)
        self.assertIn("BKE_appdir_folder_documents(documentfolder)", default_folder)

    def test_documents_are_visible_to_files_and_blend_files_open_in_place(self) -> None:
        with INFO_PLIST.open("rb") as stream:
            plist = plistlib.load(stream)

        self.assertTrue(plist["UIFileSharingEnabled"])
        self.assertTrue(plist["LSSupportsOpeningDocumentsInPlace"])
        document_types = plist["CFBundleDocumentTypes"]
        self.assertIn(
            "org.blenderfoundation.blender.file",
            document_types[0]["LSItemContentTypes"],
        )


if __name__ == "__main__":
    unittest.main()
