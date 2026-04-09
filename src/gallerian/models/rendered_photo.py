"""Rendered photo with resized variants ready for the gallery template."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RenderedPhoto:
    """
    A photo and the resized variants the template needs to display it.

    All paths are relative to the rendered HTML file's directory so
    ``<img src>`` and ``srcset`` resolve correctly when the page is opened
    from disk or served as a static site.

    Attributes:
        thumb_path: Tiny progressive JPEG used as a low-quality placeholder.
        mobile_path: Mobile-sized progressive JPEG used as the main src.
        original_path: Reference original image, kept untouched on disk.
        width: Pixel width of the original image, used for aspect-ratio CSS.
        height: Pixel height of the original image, used for aspect-ratio CSS.
        title: Optional caption to render with the photo.
    """

    thumb_path: Path
    mobile_path: Path
    original_path: Path
    width: int
    height: int
    title: str = ""
