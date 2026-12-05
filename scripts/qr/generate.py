#!/usr/bin/env python3
"""Render SNK QR codes from a segno matrix in the brand style."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import click
import segno
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG = Path(__file__).resolve().parent / "config.json"
SUPERSAMPLE = 4


def rgb(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))


def load_config() -> dict[str, Any]:
    with CONFIG.open(encoding="utf-8") as handle:
        data: dict[str, Any] = json.load(handle)
    return data


def alignment_centers(version: int) -> tuple[int, ...]:
    if version < 2:
        return ()
    return tuple(int(position) for position in segno.consts.ALIGNMENT_POS[version - 2])


def is_structural(row: int, col: int, count: int, centers: tuple[int, ...]) -> bool:
    if (row < 8 and col < 8) or (row < 8 and col >= count - 8) or (row >= count - 8 and col < 8):
        return True
    if (row == 6 and 8 <= col < count - 8) or (col == 6 and 8 <= row < count - 8):
        return True
    if centers:
        finder = ((centers[0], centers[0]), (centers[0], centers[-1]), (centers[-1], centers[0]))
        for center_row in centers:
            for center_col in centers:
                if (center_row, center_col) in finder:
                    continue
                if abs(row - center_row) <= 2 and abs(col - center_col) <= 2:
                    return True
    return False


def draw_matrix(url: str, config: dict[str, Any], light_value: str) -> Image.Image:
    size = int(config["size"])
    margin = int(config["margin"])
    inner = size - 2 * margin
    dark = rgb(str(config["colorDark"]))
    light = rgb(light_value)
    data_scale = float(config["components"]["data"])

    code = segno.make(url, error="h", boost_error=False)
    matrix = code.matrix
    count = len(matrix)
    cell = inner / count
    centers = alignment_centers(int(code.version))

    canvas = Image.new("RGBA", (size * SUPERSAMPLE, size * SUPERSAMPLE), (*light, 255))
    draw = ImageDraw.Draw(canvas)
    for row_index, row in enumerate(matrix):
        for col_index, value in enumerate(row):
            if not value:
                continue
            left = margin * SUPERSAMPLE + col_index * cell * SUPERSAMPLE
            top = margin * SUPERSAMPLE + row_index * cell * SUPERSAMPLE
            right = left + cell * SUPERSAMPLE
            bottom = top + cell * SUPERSAMPLE
            if is_structural(row_index, col_index, count, centers):
                draw.rectangle((left, top, right, bottom), fill=dark)
            else:
                radius = cell * SUPERSAMPLE * data_scale / 2
                middle_x = (left + right) / 2
                middle_y = (top + bottom) / 2
                draw.ellipse(
                    (middle_x - radius, middle_y - radius, middle_x + radius, middle_y + radius),
                    fill=dark,
                )
    return canvas.resize((size, size), Image.LANCZOS)


def decode(path: Path) -> str:
    result = subprocess.run(
        ["zbarimg", "--quiet", "--raw", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip().splitlines()[0]


@click.command()
@click.argument("name")
@click.argument("url")
@click.argument("bare", type=click.Path(path_type=Path))
@click.argument("logo", type=click.Path(path_type=Path))
@click.option("--dark", is_flag=True, help="Use the pale brand card for dark posters.")
def main(name: str, url: str, bare: Path, logo: Path, dark: bool) -> None:
    """Write a bare QR and the same QR with the SNK badge to the given paths."""
    config = load_config()
    size = int(config["size"])
    light_value = str(config["dark"]["colorLight"]) if dark else str(config["colorLight"])
    code = draw_matrix(url, config, light_value)

    bare.parent.mkdir(parents=True, exist_ok=True)
    logo.parent.mkdir(parents=True, exist_ok=True)
    code.convert("RGB").save(bare)

    inner = size - 2 * int(config["margin"])
    badge_size = round(inner * float(config["logoScale"]))
    with Image.open(ROOT / str(config["logo"])) as source:
        badge = source.convert("RGBA").resize((badge_size, badge_size), Image.LANCZOS)
    if dark:
        light = rgb(light_value)
        pixels = badge.load()
        for y_coord in range(badge.height):
            for x_coord in range(badge.width):
                red, green, blue, alpha = pixels[x_coord, y_coord]
                if alpha > 0 and red >= 250 and green >= 250 and blue >= 250:
                    pixels[x_coord, y_coord] = (*light, alpha)
    branded = code.copy()
    branded.alpha_composite(badge, ((size - badge_size) // 2, (size - badge_size) // 2))
    branded.convert("RGB").save(logo)

    decoded = decode(logo)
    if decoded != url:
        raise click.ClickException(f"{name}: decoded {decoded!r}, expected {url!r}")
    theme = "dark" if dark else "light"
    click.echo(
        f"{name}: {logo.name} {size}x{size}, {theme}, segno {segno.__version__}, zbarimg OK"
    )


if __name__ == "__main__":
    main()
