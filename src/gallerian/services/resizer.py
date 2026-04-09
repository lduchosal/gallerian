"""Generate progressive JPEG variants (thumb + mobile) for gallery photos."""

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

from PIL import Image, ImageOps

from gallerian.models.photo import Photo


@dataclass(frozen=True)
class ResizePreset:
    """
    A target variant.

    Attributes:
        name: Subdirectory name written under the output root.
        max_edge: Maximum length of the longest edge in pixels.
        quality: JPEG quality (1-95).
    """

    name: str
    max_edge: int
    quality: int


THUMB_PRESET = ResizePreset(name="thumbs", max_edge=320, quality=50)
MOBILE_PRESET = ResizePreset(name="mobile", max_edge=1600, quality=80)


@dataclass(frozen=True)
class ResizedVariants:
    """
    Paths to the resized variants of a single photo.

    Attributes:
        thumb: Path to the tiny progressive JPEG used as a placeholder.
        mobile: Path to the mobile-sized progressive JPEG used as the main src.
    """

    thumb: Path
    mobile: Path


class ImageResizer:
    """Produce thumb + mobile progressive JPEG variants for each photo."""

    def __init__(
        self,
        thumb: ResizePreset = THUMB_PRESET,
        mobile: ResizePreset = MOBILE_PRESET,
    ) -> None:
        """
        Configure the resizer presets.

        Args:
            thumb: Settings for the tiny placeholder variant.
            mobile: Settings for the main display variant.
        """
        self._thumb = thumb
        self._mobile = mobile

    def resize_all(
        self,
        photos: Iterable[Photo],
        source_root: Path,
        output_root: Path,
    ) -> List[ResizedVariants]:
        """
        Resize each photo to its thumb and mobile variants on disk.

        Output mirrors the source folder layout under
        ``output_root/<preset.name>/<rel>``. Skips work when the destination
        already exists and is not older than the source so repeated runs of
        ``gal build`` stay cheap.

        Args:
            photos: Photos with absolute paths (as produced by PhotoScanner).
            source_root: Directory the photos were scanned from. Used to
                preserve relative subfolders under each variant directory.
            output_root: Base directory under which the ``thumbs/`` and
                ``mobile/`` subdirectories are created.

        Returns:
            One :class:`ResizedVariants` per input photo, in input order.
        """
        resolved_root = source_root.resolve()
        results: List[ResizedVariants] = []
        for photo in photos:
            rel = photo.path.relative_to(resolved_root)
            thumb_path = output_root / self._thumb.name / rel
            mobile_path = output_root / self._mobile.name / rel
            self._render(photo.path, thumb_path, self._thumb)
            self._render(photo.path, mobile_path, self._mobile)
            results.append(ResizedVariants(thumb=thumb_path, mobile=mobile_path))
        return results

    def _render(self, source: Path, dest: Path, preset: ResizePreset) -> None:
        """
        Render ``source`` into ``dest`` using ``preset``.

        Idempotent: returns immediately when ``dest`` already exists and is
        at least as recent as ``source``. Applies EXIF orientation so
        portrait photos with an Orientation tag come out right-side-up, and
        converts to RGB so PNG/WebP inputs with alpha are accepted by JPEG.
        """
        if dest.exists() and dest.stat().st_mtime >= source.stat().st_mtime:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as image:
            oriented = ImageOps.exif_transpose(image)
            rgb = oriented.convert("RGB")
            rgb.thumbnail(
                (preset.max_edge, preset.max_edge),
                resample=Image.Resampling.LANCZOS,
            )
            rgb.save(
                dest,
                format="JPEG",
                quality=preset.quality,
                progressive=True,
                optimize=True,
            )
