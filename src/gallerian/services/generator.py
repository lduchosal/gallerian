"""Render a list of :class:`Photo` into a mobile-first masonry HTML page."""

import os
from dataclasses import replace
from pathlib import Path
from typing import Sequence

from jinja2 import Environment, PackageLoader, select_autoescape

from gallerian.models.photo import Photo


class GalleryGenerator:
    """Render the masonry gallery template with the supplied photos."""

    def __init__(self, template_name: str = "gallery.html.j2") -> None:
        """
        Initialize the Jinja2 environment.

        Args:
            template_name: Name of the template file shipped in the package.
        """
        self._env = Environment(
            loader=PackageLoader("gallerian", "templates"),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._template_name = template_name

    def render(self, photos: Sequence[Photo], title: str = "Gallery") -> str:
        """
        Return the HTML page for ``photos``.

        Args:
            photos: Photos to display, ordered as they should appear.
            title: Page title shown in the browser tab and header.

        Returns:
            The rendered HTML document as a string.
        """
        return self._env.get_template(self._template_name).render(
            photos=photos, title=title
        )

    def write(
        self,
        photos: Sequence[Photo],
        output: Path,
        title: str = "Gallery",
    ) -> Path:
        """
        Render and write the gallery to ``output``.

        Photo paths are rebased relative to ``output``'s parent directory so
        that ``<img src="...">`` resolves correctly when the HTML is opened
        from disk.

        Args:
            photos: Photos to display.
            output: Target HTML file. Parent directories are created.
            title: Page title.

        Returns:
            The output path, for chaining.
        """
        output.parent.mkdir(parents=True, exist_ok=True)
        base_dir = output.parent.resolve()
        rebased = [
            replace(photo, path=Path(os.path.relpath(photo.path, base_dir)))
            for photo in photos
        ]
        html = self.render(rebased, title=title)
        output.write_text(html, encoding="utf-8")
        return output
