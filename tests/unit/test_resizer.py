"""Tests for :class:`gallerian.services.resizer.ImageResizer`."""

from pathlib import Path

from PIL import Image

from gallerian.services.resizer import (
    MOBILE_PRESET,
    THUMB_PRESET,
    ImageResizer,
    ResizePreset,
)
from gallerian.services.scanner import PhotoScanner


def test_resize_all_writes_thumb_and_mobile_under_output_root(
    tmp_path: Path, image_dir: Path
) -> None:
    photos = PhotoScanner().scan(image_dir)
    out = tmp_path / "site"
    variants = ImageResizer().resize_all(photos, source_root=image_dir, output_root=out)
    assert len(variants) == len(photos)
    for var in variants:
        assert var.thumb.exists()
        assert var.mobile.exists()
        assert var.thumb.parent.name == THUMB_PRESET.name
        assert var.mobile.parent.name == MOBILE_PRESET.name


def test_resized_jpegs_are_progressive(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    out = tmp_path / "site"
    variants = ImageResizer().resize_all(photos, source_root=image_dir, output_root=out)
    for var in variants:
        with Image.open(var.thumb) as image:
            assert image.info.get("progressive") or image.info.get("progression")
        with Image.open(var.mobile) as image:
            assert image.info.get("progressive") or image.info.get("progression")


def test_resize_respects_max_edge(tmp_path: Path) -> None:
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    Image.new("RGB", (4000, 2000), color=(128, 128, 128)).save(
        src_dir / "wide.jpg", "JPEG"
    )
    photos = PhotoScanner().scan(src_dir)
    out = tmp_path / "out"
    variants = ImageResizer(
        thumb=ResizePreset(name="thumbs", max_edge=160, quality=50),
        mobile=ResizePreset(name="mobile", max_edge=800, quality=80),
    ).resize_all(photos, source_root=src_dir, output_root=out)
    with Image.open(variants[0].thumb) as image:
        assert max(image.size) == 160
    with Image.open(variants[0].mobile) as image:
        assert max(image.size) == 800


def test_resize_is_idempotent(tmp_path: Path, image_dir: Path) -> None:
    photos = PhotoScanner().scan(image_dir)
    out = tmp_path / "site"
    resizer = ImageResizer()

    first = resizer.resize_all(photos, source_root=image_dir, output_root=out)
    first_mtimes = {v.thumb: v.thumb.stat().st_mtime for v in first}

    resizer.resize_all(photos, source_root=image_dir, output_root=out)
    for path, mtime in first_mtimes.items():
        assert path.stat().st_mtime == mtime, f"{path} was re-encoded"
