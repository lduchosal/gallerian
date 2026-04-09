"""Tests for :class:`gallerian.services.scanner.PhotoScanner`."""

from pathlib import Path

import pytest

from gallerian.services.scanner import PhotoScanner


def test_scan_returns_all_supported_images(image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    assert len(photos) == 3
    assert {p.path.name for p in photos} == {
        "photo_0.jpg",
        "photo_1.jpg",
        "photo_2.jpg",
    }


def test_scan_skips_unsupported_files(image_dir: Path) -> None:
    (image_dir / "notes.txt").write_text("hello")
    photos = PhotoScanner().scan(image_dir)
    assert all(p.path.suffix == ".jpg" for p in photos)


def test_scan_missing_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        PhotoScanner().scan(tmp_path / "missing")
