"""Scan a directory and produce :class:`Photo` instances."""

from pathlib import Path
from typing import Iterable, List

from PIL import Image, ImageOps

from gallerian.models.photo import Photo

SUPPORTED_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif"})


class PhotoScanner:
    """Walk a directory and collect supported image files as :class:`Photo`."""

    def __init__(self, extensions: Iterable[str] = SUPPORTED_EXTENSIONS) -> None:
        """
        Configure the scanner.

        Args:
            extensions: Iterable of file extensions (with leading dot) to keep.
        """
        self._extensions = {ext.lower() for ext in extensions}

    def scan(self, root: Path) -> List[Photo]:
        """
        Return all photos found below ``root`` sorted by path.

        Args:
            root: Directory to scan recursively.

        Returns:
            A list of :class:`Photo` instances ordered by their relative path.

        Raises:
            FileNotFoundError: If ``root`` does not exist.
            NotADirectoryError: If ``root`` is not a directory.
        """
        if not root.exists():
            raise FileNotFoundError(root)
        if not root.is_dir():
            raise NotADirectoryError(root)

        photos: List[Photo] = []
        for entry in sorted(root.rglob("*")):
            if not entry.is_file():
                continue
            if entry.suffix.lower() not in self._extensions:
                continue
            photo = self._read(entry)
            if photo is not None:
                photos.append(photo)
        return photos

    def _read(self, entry: Path) -> Photo | None:
        """
        Open ``entry`` with PIL and build a :class:`Photo`.

        The stored path is absolute so the renderer can rebase it relative
        to whatever output file the gallery is written to. Returns ``None``
        when the file cannot be opened so a single corrupt image does not
        break the whole generation.
        """
        try:
            with Image.open(entry) as image:
                # Apply EXIF orientation so portrait photos with an
                # Orientation tag report their displayed dimensions, matching
                # what the resizer will write to disk.
                oriented = ImageOps.exif_transpose(image)
                width, height = oriented.size
        except (OSError, ValueError):
            return None

        return Photo(
            path=entry.resolve(),
            width=width,
            height=height,
            title=entry.stem,
        )
