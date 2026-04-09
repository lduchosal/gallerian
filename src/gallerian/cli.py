"""Command line interface for gallerian."""

from pathlib import Path

import click
from click_help_colors import HelpColorsGroup

from gallerian import __version__
from gallerian.services.generator import GalleryGenerator
from gallerian.services.scanner import PhotoScanner


@click.group(
    cls=HelpColorsGroup,
    help_headers_color="yellow",
    help_options_color="green",
)
@click.version_option(version=__version__, prog_name="gal")
def cli() -> None:
    """Mobile-first masonry photo gallery generator."""


@cli.command()
@click.argument(
    "source",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False, path_type=Path),
    default=Path("index.html"),
    show_default=True,
    help="Path of the generated HTML file.",
)
@click.option(
    "-t",
    "--title",
    default="Gallery",
    show_default=True,
    help="Page title.",
)
def build(source: Path, output: Path, title: str) -> None:
    """
    Build a masonry gallery from the images in SOURCE.

    Args:
        source: Directory containing the images to scan.
        output: Path of the generated HTML file.
        title: Page title shown in the browser tab and header.

    Raises:
        Exit: If no supported images are found in ``source``.
    """
    photos = PhotoScanner().scan(source)
    if not photos:
        click.echo(f"No supported images found in {source}", err=True)
        raise click.exceptions.Exit(code=1)

    generator = GalleryGenerator()
    generator.write(photos, output=output, source_root=source, title=title)
    click.echo(f"Wrote {len(photos)} photos to {output}")
