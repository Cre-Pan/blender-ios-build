# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

"""Small iOS platform policy helpers shared by add-on installers."""

__all__ = (
    "archive_native_code_members",
    "archive_native_code_message",
)


_NATIVE_SUFFIXES = (
    ".a",
    ".bundle",
    ".dylib",
    ".pyd",
    ".so",
)


def _wheel_is_pure_python(filename: str) -> bool:
    """Return true for a wheel whose ABI and platform tags contain no native code."""
    filename = filename.rsplit("/", 1)[-1]
    if not filename.lower().endswith(".whl"):
        return False

    tags = filename[:-4].rsplit("-", 3)
    return len(tags) == 4 and tags[-2:] == ["none", "any"]


def archive_native_code_members(filepath: str) -> tuple[str, ...]:
    """List archive members which iOS cannot load from a writable add-on directory."""
    import zipfile

    if not zipfile.is_zipfile(filepath):
        return ()

    unsupported = []
    with zipfile.ZipFile(filepath, "r") as archive:
        for member in archive.namelist():
            member_lower = member.lower()
            basename = member_lower.rsplit("/", 1)[-1]
            if not basename:
                continue
            if ".framework/" in member_lower:
                unsupported.append(member)
            elif basename.endswith(_NATIVE_SUFFIXES):
                unsupported.append(member)
            elif basename.endswith(".whl") and not _wheel_is_pure_python(basename):
                unsupported.append(member)

    return tuple(unsupported)


def archive_native_code_message(filepath: str) -> str | None:
    """Return a concise user-facing explanation when an archive is not installable on iOS."""
    unsupported = archive_native_code_members(filepath)
    if not unsupported:
        return None

    sample = ", ".join(repr(member) for member in unsupported[:3])
    if len(unsupported) > 3:
        sample += ", ..."
    return (
        "iOS can install only Python-only add-ons and extensions; "
        "this archive contains native code that cannot be loaded from the app sandbox: "
        + sample
    )
