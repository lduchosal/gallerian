"""Photo model representing a single image in a gallery."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Photo:
    """
    A single photo with the metadata required by the masonry layout.

    Attributes:
        path: Relative path to the original image, used in the rendered HTML.
        width: Pixel width of the original image.
        height: Pixel height of the original image.
        title: Optional caption to render with the photo.
        aspect_ratio: ``width / height`` derived ratio used by the template
            to reserve layout space and avoid mobile layout shift.
    """

    path: Path
    width: int
    height: int
    title: str = ""

    @property
    def aspect_ratio(self) -> float:
        """
        Return ``width / height`` so the template can reserve space.

        A non-zero ratio is required to avoid layout shift on mobile.
        """
        if self.height == 0:
            return 1.0
        return self.width / self.height
