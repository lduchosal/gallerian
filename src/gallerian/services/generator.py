"""Render a list of :class:`Photo` into a mobile-first masonry HTML page."""

import os
from pathlib import Path
from typing import List, Sequence

from jinja2 import Environment, PackageLoader, select_autoescape

from gallerian.models.photo import Photo
from gallerian.models.rendered_photo import RenderedPhoto
from gallerian.services.archiver import OriginalArchiver
from gallerian.services.resizer import ImageResizer


def _format_bytes(num: int) -> str:
    """Return ``num`` as a short human-readable string (e.g. ``1.2 GB``)."""
    size = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


class GalleryGenerator:
    """Render the masonry gallery template with the supplied photos."""

    def __init__(
        self,
        template_name: str = "gallery.html.j2",
        resizer: ImageResizer | None = None,
        archiver: OriginalArchiver | None = None,
    ) -> None:
        """
        Initialize the Jinja2 environment.

        Args:
            template_name: Name of the template file shipped in the package.
            resizer: Override the default :class:`ImageResizer`. Mostly
                useful for tests that want to use custom presets.
            archiver: Override the default :class:`OriginalArchiver`. Mostly
                useful for tests.
        """
        self._env = Environment(
            loader=PackageLoader("gallerian", "templates"),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._template_name = template_name
        self._resizer = resizer or ImageResizer()
        self._archiver = archiver or OriginalArchiver()

    def render(
        self,
        photos: Sequence[RenderedPhoto],
        title: str = "Gallery",
        archive_path: Path | None = None,
        archive_size: str | None = None,
    ) -> str:
        """
        Return the HTML page for ``photos``.

        Args:
            photos: Rendered photos with paths already relative to the
                target HTML file's directory.
            title: Page title shown in the browser tab and header.
            archive_path: Optional path to a ZIP of the originals, relative
                to the HTML file. When set, a download link is rendered.
            archive_size: Optional pre-formatted size string (e.g.
                ``1.0 GB``) shown next to the download link.

        Returns:
            The rendered HTML document as a string.
        """
        return self._env.get_template(self._template_name).render(
            photos=photos,
            title=title,
            archive_path=archive_path,
            archive_size=archive_size,
        )

    def write(
        self,
        photos: Sequence[Photo],
        output: Path,
        source_root: Path,
        title: str = "Gallery",
    ) -> Path:
        """
        Resize, archive, then render and write the gallery to ``output``.

        Three things are written next to ``output``:

        - ``thumbs/`` and ``mobile/`` — progressive JPEG variants for the
          ``<img srcset>`` (built by :class:`ImageResizer`).
        - ``originals.zip`` — bundle of the originals for one-click
          download (built by :class:`OriginalArchiver`).
        - The HTML file itself, with paths relative to ``output``'s parent
          so ``<img src>``, ``srcset`` and the download link all resolve
          correctly when the page is opened from disk.

        Args:
            photos: Photos to display, as produced by :class:`PhotoScanner`.
            output: Target HTML file. Parent directories are created.
            source_root: Directory the photos were scanned from. Used by
                the resizer and archiver to preserve relative subfolders.
            title: Page title.

        Returns:
            The output path, for chaining.
        """
        output.parent.mkdir(parents=True, exist_ok=True)
        base_dir = output.parent.resolve()

        variants = self._resizer.resize_all(
            photos, source_root=source_root, output_root=base_dir
        )

        archive_abs = self._archiver.archive(
            photos, source_root=source_root, output=base_dir / "originals.zip"
        )
        archive_rel = Path(os.path.relpath(archive_abs, base_dir))
        archive_size = _format_bytes(archive_abs.stat().st_size)

        rendered: List[RenderedPhoto] = [
            RenderedPhoto(
                thumb_path=Path(os.path.relpath(var.thumb, base_dir)),
                mobile_path=Path(os.path.relpath(var.mobile, base_dir)),
                original_path=Path(os.path.relpath(photo.path, base_dir)),
                width=photo.width,
                height=photo.height,
                title=photo.title,
            )
            for photo, var in zip(photos, variants)
        ]

        html = self.render(
            rendered,
            title=title,
            archive_path=archive_rel,
            archive_size=archive_size,
        )
        output.write_text(html, encoding="utf-8")
        return output
