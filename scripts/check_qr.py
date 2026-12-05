#!/usr/bin/env python3
"""Formal, no-vision checks for the SNK styled-QR standard."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import click
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "scripts/qr/config.json"
ENV = ROOT / "brand/brand.env"
ASSETS = ROOT / "brand/assets"
NAMES = {
    "tg": "SNK_TELEGRAM",
    "vk": "SNK_VK",
    "repo": "SNK_REPO",
    "form": "SNK_FORM_URL",
    "faq": "SNK_FAQ_URL",
    "stream": "SNK_STREAM_URL",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    sys.exit(1)


def load_config() -> dict[str, Any]:
    with CONFIG.open(encoding="utf-8") as handle:
        data: dict[str, Any] = json.load(handle)
    return data


def load_env() -> dict[str, str]:
    text = ENV.read_text(encoding="utf-8")
    return dict(re.findall(r"^([A-Z_]+)='([^']*)'", text, re.MULTILINE))


def is_placeholder(url: str) -> bool:
    return not url or "PLACEHOLDER" in url or url.startswith("https://example.invalid/")


def is_light(pixel: tuple[int, int, int], light: tuple[int, int, int]) -> bool:
    return all(abs(actual - expected) <= 12 for actual, expected in zip(pixel, light))


def decode(path: Path) -> str:
    result = subprocess.run(
        ["zbarimg", "--quiet", "--raw", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip().splitlines()[0]


def rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return (
        int(value[0:2], 16),
        int(value[2:4], 16),
        int(value[4:6], 16),
    )


def check_image(
    path: Path,
    url: str,
    config: dict[str, Any],
    name: str,
    placeholder: bool,
    light_value: str,
    theme: str,
) -> None:
    if not path.exists():
        fail(f"{name}: missing {path}")
    image = Image.open(path)
    size = int(config["size"])
    if image.size != (size, size):
        fail(f"{name}: size {image.size}, expected {size}x{size}")
    if image.mode == "RGBA" and image.getchannel("A").getextrema() != (255, 255):
        fail(f"{name}: transparent pixels present")
    image = image.convert("RGBA")
    counts: Counter[tuple[int, int, int, int]] = Counter(image.get_flattened_data())

    dark = rgb(str(config["colorDark"]))
    light = rgb(light_value)
    accent = rgb(str(config["placeholder"]["accent"]))
    dark_key = (*dark, 255)
    light_key = (*light, 255)
    accent_key = (*accent, 255)

    if placeholder:
        if counts[light_key] < size * size // 4:
            fail(f"{name}: placeholder lacks {theme} background")
        if counts[dark_key] < 100 or counts[accent_key] < 100:
            fail(f"{name}: placeholder lacks brand frame or coral accent")
        print(f"OK {name}: branded {theme} placeholder, no QR decode expected")
        return

    decoded = decode(path)
    if decoded != url:
        fail(f"{name}: decoded {decoded!r}, expected {url!r}")

    margin = int(config["margin"])
    xs: list[int] = []
    ys: list[int] = []
    for y in range(size):
        for x in range(size):
            if not is_light(image.getpixel((x, y))[:3], light):
                xs.append(x)
                ys.append(y)
    quiet = min(min(xs), min(ys), size - 1 - max(xs), size - 1 - max(ys))
    if quiet < margin - 12:
        fail(f"{name}: quiet zone {quiet}px, expected at least {margin - 12}px")

    if counts[dark_key] < size * size // 100:
        fail(f"{name}: too few {config['colorDark']} modules: {counts[dark_key]}")
    if counts[(0, 0, 0, 255)] > 0:
        fail(f"{name}: pure black modules present, brand uses {config['colorDark']}")

    if float(config["logoScale"]) > float(config["logoMaxShare"]):
        fail("logoScale exceeds the brand limit")
    badge = round((size - 2 * margin) * float(config["logoScale"]))
    left = (size - badge) // 2
    right = left + badge
    ring = (left + 1, left + 2, right - 2, right - 1)
    for y in ring:
        for x in range(left + 3, right - 3):
            if not is_light(image.getpixel((x, y))[:3], light):
                fail(f"{name}: logo square border is not {theme} at ({x}, {y})")
    for x in ring:
        for y in range(left + 3, right - 3):
            if not is_light(image.getpixel((x, y))[:3], light):
                fail(f"{name}: logo square border is not {theme} at ({x}, {y})")
    inside = Counter(
        image.crop((left + 4, left + 4, right - 4, right - 4)).get_flattened_data()
    )
    if inside[dark_key] < 100 or inside[accent_key] < 50:
        fail(f"{name}: signal icon missing in the logo square")

    with tempfile.TemporaryDirectory() as tmp:
        small = Path(tmp) / "small.png"
        image.convert("RGB").resize((size // 2, size // 2), Image.LANCZOS).save(small)
        if decode(small) != url:
            fail(f"{name}: QR is not readable after downscaling to {size // 2}px")

    print(
        f"OK {name}: {size}x{size}, {theme}, quiet zone {quiet}px, logo {badge}px "
        f"({badge / size:.1%}), zbarimg and downscaled decode OK"
    )


@click.command()
@click.option(
    "--theme",
    type=click.Choice(["light", "dark"]),
    default="light",
    show_default=True,
    help="QR variant to check.",
)
def main(theme: str) -> None:
    config = load_config()
    env = load_env()
    light_value = str(config["dark"]["colorLight"]) if theme == "dark" else str(config["colorLight"])
    suffix = "-dark" if theme == "dark" else ""
    for name, key in NAMES.items():
        url = env.get(key, "")
        if not url:
            fail(f"{name}: {key} missing in brand.env")
        check_image(
            ASSETS / f"qr-{name}-logo{suffix}.png",
            url,
            config,
            name,
            is_placeholder(url),
            light_value,
            theme,
        )


if __name__ == "__main__":
    main()
