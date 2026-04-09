"""Pytest fixtures shared across the gallerian test suite."""

from pathlib import Path

import pytest
from PIL import Image


@pytest.fixture()
def image_dir(tmp_path: Path) -> Path:
    """Return a temp directory containing a couple of small JPEG files."""
    for index, size in enumerate([(120, 80), (80, 120), (100, 100)]):
        image = Image.new("RGB", size, color=(index * 40, 100, 200 - index * 40))
        image.save(tmp_path / f"photo_{index}.jpg", "JPEG")
    return tmp_path
