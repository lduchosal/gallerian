"""End-to-end test of the ``gallerian build`` command."""

from pathlib import Path

from click.testing import CliRunner

from gallerian.cli import cli


def test_build_command_writes_html(tmp_path: Path, image_dir: Path) -> None:
    output = tmp_path / "site" / "index.html"
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["build", str(image_dir), "-o", str(output), "-t", "Trip"],
    )
    assert result.exit_code == 0, result.output
    assert output.exists()
    assert "Wrote 3 photos" in result.output
