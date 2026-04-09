"""End-to-end test of the ``gallerian build`` command."""

from pathlib import Path

from click.testing import CliRunner

from gallerian.cli import cli


def test_build_command_writes_html(tmp_path: Path, image_dir: Path) -> None:
    output = tmp_path / "site" / "index.html"
    result = CliRunner().invoke(
        cli,
        ["build", str(image_dir), "-o", str(output), "-t", "Trip"],
    )
    assert result.exit_code == 0, result.output
    assert output.exists()
    assert "Wrote 3 photos" in result.output
    assert (tmp_path / "site" / "thumbs").is_dir()
    assert (tmp_path / "site" / "mobile").is_dir()
    assert (tmp_path / "site" / "originals.zip").is_file()
    assert "Download originals" in output.read_text(encoding="utf-8")
