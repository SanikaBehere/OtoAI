"""Simple image quality and color cue checks."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev

from PIL import Image, ImageFilter, ImageStat


@dataclass(frozen=True)
class ImageQuality:
    width: int
    height: int
    brightness: float
    contrast: float
    sharpness: float
    red_pixel_ratio: float
    yellow_brown_pixel_ratio: float
    notes: tuple[str, ...]


def _ratio_color_pixels(image: Image.Image) -> tuple[float, float]:
    rgb = image.convert("RGB").resize((128, 128))
    pixels = list(rgb.getdata())
    total = max(len(pixels), 1)

    red_count = 0
    yellow_brown_count = 0
    for red, green, blue in pixels:
        if red > 120 and red > green * 1.15 and red > blue * 1.25:
            red_count += 1
        if red > 90 and green > 55 and blue < 95 and red >= green >= blue:
            yellow_brown_count += 1

    return red_count / total, yellow_brown_count / total


def assess_image_quality(image_path: str | Path | Image.Image) -> ImageQuality:
    """Return lightweight quality metrics useful for app/report context."""

    image = Image.open(image_path) if not isinstance(image_path, Image.Image) else image_path
    image = image.convert("RGB")
    width, height = image.size

    grayscale = image.convert("L")
    stat = ImageStat.Stat(grayscale)
    brightness = float(stat.mean[0])
    contrast = float(stat.stddev[0])

    edge = grayscale.filter(ImageFilter.FIND_EDGES)
    edge_values = list(edge.resize((128, 128)).getdata())
    sharpness = pstdev(edge_values) if len(edge_values) > 1 else 0.0
    red_ratio, yellow_brown_ratio = _ratio_color_pixels(image)

    notes: list[str] = []
    if min(width, height) < 224:
        notes.append("Low resolution may reduce model reliability.")
    if brightness < 45:
        notes.append("Image appears dark.")
    elif brightness > 220:
        notes.append("Image appears overexposed.")
    if contrast < 25:
        notes.append("Low contrast may obscure tympanic membrane landmarks.")
    if sharpness < 8:
        notes.append("Image may be blurred or out of focus.")
    if not notes:
        notes.append("Image quality checks did not flag major technical issues.")

    return ImageQuality(
        width=width,
        height=height,
        brightness=round(brightness, 2),
        contrast=round(contrast, 2),
        sharpness=round(sharpness, 2),
        red_pixel_ratio=round(red_ratio, 4),
        yellow_brown_pixel_ratio=round(yellow_brown_ratio, 4),
        notes=tuple(notes),
    )


def quality_to_dict(quality: ImageQuality) -> dict[str, object]:
    return {
        "width": quality.width,
        "height": quality.height,
        "brightness": quality.brightness,
        "contrast": quality.contrast,
        "sharpness": quality.sharpness,
        "red_pixel_ratio": quality.red_pixel_ratio,
        "yellow_brown_pixel_ratio": quality.yellow_brown_pixel_ratio,
        "notes": list(quality.notes),
    }


def average_quality(qualities: list[ImageQuality]) -> dict[str, float]:
    """Summarize a list of quality values for dataset checks."""

    if not qualities:
        return {}
    return {
        "brightness": round(mean(q.brightness for q in qualities), 2),
        "contrast": round(mean(q.contrast for q in qualities), 2),
        "sharpness": round(mean(q.sharpness for q in qualities), 2),
    }

