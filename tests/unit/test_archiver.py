"""Tests for :class:`gallerian.services.archiver.OriginalArchiver`."""

import os
import time
import zipfile
from pathlib import Path

from gallerian.services.archiver import OriginalArchiver
from gallerian.services.scanner import PhotoScanner


def test_archive_contains_each_photo_relative(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "originals.zip"
    result = OriginalArchiver().archive(photos, source_root=image_dir, output=output)
    assert result == output
    assert output.exists()
    with zipfile.ZipFile(output) as zf:
        names = set(zf.namelist())
    expected = {
        photo.path.relative_to(image_dir.resolve()).as_posix() for photo in photos
    }
    assert names == expected


def test_archive_uses_zip_stored(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "originals.zip"
    OriginalArchiver().archive(photos, source_root=image_dir, output=output)
    with zipfile.ZipFile(output) as zf:
        for info in zf.infolist():
            assert info.compress_type == zipfile.ZIP_STORED


def test_archive_is_idempotent(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "originals.zip"
    archiver = OriginalArchiver()

    archiver.archive(photos, source_root=image_dir, output=output)
    first_mtime = output.stat().st_mtime

    archiver.archive(photos, source_root=image_dir, output=output)
    assert output.stat().st_mtime == first_mtime, "ZIP was rebuilt unnecessarily"


def test_archive_rebuilds_when_source_is_newer(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "originals.zip"
    archiver = OriginalArchiver()

    archiver.archive(photos, source_root=image_dir, output=output)
    first_mtime = output.stat().st_mtime

    # Touch one source file to make it newer than the zip.
    time.sleep(0.05)
    new_time = time.time()
    os.utime(photos[0].path, (new_time, new_time))

    archiver.archive(photos, source_root=image_dir, output=output)
    assert output.stat().st_mtime > first_mtime, "ZIP was not rebuilt"
