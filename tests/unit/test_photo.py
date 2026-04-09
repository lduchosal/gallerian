"""Tests for :class:`gallerian.models.photo.Photo`."""

from pathlib import Path

from gallerian.models.photo import Photo


def test_aspect_ratio_landscape() -> None:
    assert Photo(path=Path("a.jpg"), width=200, height=100).aspect_ratio == 2.0


def test_aspect_ratio_zero_height_defaults_to_one() -> None:
    assert Photo(path=Path("a.jpg"), width=200, height=0).aspect_ratio == 1.0
