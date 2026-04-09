"""Tests for :class:`gallerian.services.generator.GalleryGenerator`."""

from pathlib import Path

from gallerian.services.generator import GalleryGenerator
from gallerian.services.scanner import PhotoScanner


def test_render_contains_each_photo(image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    html = GalleryGenerator().render(photos, title="Trip")
    assert "<title>Trip</title>" in html
    for photo in photos:
        assert str(photo.path) in html


def test_write_creates_file(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "index.html"
    result = GalleryGenerator().write(photos, output=output, title="Trip")
    assert result == output
    assert output.exists()
    assert "<!doctype html>" in output.read_text(encoding="utf-8")
