#!/usr/bin/env python3
"""Convert post PDFs to lossless PNG at exact platform dimensions."""

from __future__ import annotations

import subprocess
from pathlib import Path

import click
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
POST_SIZES: dict[str, tuple[int, int]] = {
    "post-portrait": (1080, 1350),
    "post-square": (1080, 1080),
}


@click.command()
@click.option(
    "--pdf-dir",
    type=click.Path(path_type=Path),
    default=ROOT / "brand" / "preview",
    show_default=True,
    help="Directory with compiled post PDFs.",
)
@click.option(
    "--out-dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory; defaults to --pdf-dir.",
)
@click.option(
    "--dpi",
    type=click.IntRange(min=1),
    default=72,
    show_default=True,
    help="Rendering resolution; 72 gives exact point-to-pixel size.",
)
def main(pdf_dir: Path, out_dir: Path | None, dpi: int) -> None:
    """Render each post PDF to PNG and verify its pixel dimensions."""
    destination = out_dir if out_dir is not None else pdf_dir
    destination.mkdir(parents=True, exist_ok=True)

    for name, expected in POST_SIZES.items():
        source = pdf_dir / f"{name}.pdf"
        if not source.is_file():
            raise click.ClickException(f"Missing PDF: {source}")

        target = destination / name
        subprocess.run(
            [
                "pdftoppm",
                "-png",
                "-r",
                str(dpi),
                "-singlefile",
                str(source),
                str(target),
            ],
            check=True,
        )

        image_path = target.with_suffix(".png")
        with Image.open(image_path) as image:
            actual = image.size
        if actual != expected:
            raise click.ClickException(
                f"{image_path.name}: expected {expected[0]}x{expected[1]}, "
                f"got {actual[0]}x{actual[1]}"
            )
        click.echo(f"{image_path}: {actual[0]}x{actual[1]}, PNG (lossless)")


if __name__ == "__main__":
    main()
