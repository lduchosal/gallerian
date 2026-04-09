"""Tests for :class:`gallerian.services.generator.GalleryGenerator`."""

from pathlib import Path

from gallerian.models.rendered_photo import RenderedPhoto
from gallerian.services.generator import GalleryGenerator
from gallerian.services.scanner import PhotoScanner


def test_render_emits_thumb_and_mobile_in_srcset() -> None:
    photos = [
        RenderedPhoto(
            thumb_path=Path("thumbs/a.jpg"),
            mobile_path=Path("mobile/a.jpg"),
            original_path=Path("export/a.jpg"),
            width=120,
            height=80,
            title="A",
        ),
    ]
    html = GalleryGenerator().render(photos, title="Trip")
    assert "<title>Trip</title>" in html
    assert 'src="mobile/a.jpg"' in html
    assert "thumbs/a.jpg 320w" in html
    assert "mobile/a.jpg 1600w" in html


def test_render_emits_download_link_when_archive_set() -> None:
    photos = [
        RenderedPhoto(
            thumb_path=Path("thumbs/a.jpg"),
            mobile_path=Path("mobile/a.jpg"),
            original_path=Path("export/a.jpg"),
            width=120,
            height=80,
            title="A",
        ),
    ]
    html = GalleryGenerator().render(
        photos,
        title="Trip",
        archive_path=Path("originals.zip"),
        archive_size="1.0 GB",
    )
    assert 'href="originals.zip"' in html
    assert "1.0 GB" in html
    assert "Download originals" in html


def test_render_omits_download_link_without_archive() -> None:
    html = GalleryGenerator().render([], title="Trip")
    assert "Download originals" not in html
    assert "originals.zip" not in html


def test_write_creates_html_and_variant_dirs(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    output = tmp_path / "out" / "index.html"
    result = GalleryGenerator().write(
        photos, output=output, source_root=image_dir, title="Trip"
    )
    assert result == output
    assert output.exists()
    assert "<!doctype html>" in output.read_text(encoding="utf-8")
    assert (tmp_path / "out" / "thumbs").is_dir()
    assert (tmp_path / "out" / "mobile").is_dir()
    assert len(list((tmp_path / "out" / "thumbs").glob("*.jpg"))) == 3
    assert len(list((tmp_path / "out" / "mobile").glob("*.jpg"))) == 3
    assert (tmp_path / "out" / "originals.zip").is_file()
