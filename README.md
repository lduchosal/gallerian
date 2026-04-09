# gallerian

Mobile-first masonry photo gallery generator.

`gallerian` scans a folder of images and produces a single self-contained
HTML page using a CSS multi-column masonry layout that adapts from 2 columns
on phones up to 6 columns on wide desktops.

## Install

```sh
pdm install
pdm install -G dev
```

## Usage

```sh
pdm run gallerian build /path/to/photos -o site/index.html -t "My Trip"
```

Open `site/index.html` in a browser. The HTML references the original images
by their relative path, so keep `index.html` next to (or above) the photos
directory.

## Supported formats

`.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`

## Quality

Run the full quality pipeline (format, lint, type-check, docstring coverage,
dead-code, tests) with:

```sh
./publish.sh --quality
```

## Release

```sh
./publish.sh --patch   # or --minor / --major
```
