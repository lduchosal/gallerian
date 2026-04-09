"""Bundle the original photos into a single ZIP for one-click download."""

import zipfile
from pathlib import Path
from typing import Sequence

from gallerian.models.photo import Photo


class OriginalArchiver:
    """Build a ZIP archive of the original photos next to the gallery."""

    def archive(
        self,
        photos: Sequence[Photo],
        source_root: Path,
        output: Path,
    ) -> Path:
        """
        Bundle ``photos`` into ``output`` as a ZIP archive.

        Uses ``ZIP_STORED`` (no compression) because JPEGs already are
        compressed — DEFLATE saves 0% and burns CPU. The archive is rebuilt
        only when ``output`` is missing or older than the newest source
        file, so repeated ``gal build`` runs stay cheap.

        Inside the ZIP each photo is stored at its path relative to
        ``source_root``, preserving any nested folders.

        Args:
            photos: Photos with absolute paths (as produced by PhotoScanner).
            source_root: Directory the photos were scanned from.
            output: Target ZIP file. Parent directories are created.

        Returns:
            The path of the resulting ZIP archive.
        """
        resolved_root = source_root.resolve()
        if self._is_up_to_date(photos, output):
            return output

        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as zf:
            for photo in photos:
                arcname = photo.path.relative_to(resolved_root)
                zf.write(photo.path, arcname=str(arcname))
        return output

    def _is_up_to_date(self, photos: Sequence[Photo], output: Path) -> bool:
        """Return True if ``output`` exists and is newer than every source."""
        if not output.exists():
            return False
        zip_mtime = output.stat().st_mtime
        return all(photo.path.stat().st_mtime <= zip_mtime for photo in photos)
