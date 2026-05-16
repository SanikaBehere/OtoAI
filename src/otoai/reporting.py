"""Prediction report generation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import textwrap

from PIL import Image

from otoai.constants import CONDITION_SUMMARIES, DISPLAY_NAMES, REPORT_DISCLAIMER
from otoai.quality import ImageQuality, assess_image_quality


@dataclass(frozen=True)
class PredictionResult:
    predicted_class: str
    confidence: float
    probabilities: dict[str, float]
    model_name: str


def format_probability(value: float) -> str:
    return f"{value * 100:.1f}%"


def build_report_markdown(
    image_name: str,
    prediction: PredictionResult,
    quality: ImageQuality | None = None,
    generated_at: datetime | None = None,
) -> str:
    """Create a concise user-facing markdown report from model output."""

    generated_at = generated_at or datetime.now()
    quality = quality or assess_image_quality(image_name)
    display_name = DISPLAY_NAMES.get(prediction.predicted_class, prediction.predicted_class)
    summary = CONDITION_SUMMARIES.get(prediction.predicted_class, "No summary available.")

    confidence_note = "High"
    if prediction.confidence < 0.60:
        confidence_note = "Low"
    elif prediction.confidence < 0.80:
        confidence_note = "Moderate"

    quality_note = "Image quality checks did not flag major technical issues."
    if quality.notes:
        quality_note = quality.notes[0]

    return textwrap.dedent(
        f"""
        # OtoAI Assessment Report

        **Date:** {generated_at.strftime("%Y-%m-%d %H:%M")}
        **Image:** {Path(image_name).name}

        ## Result

        **Predicted condition:** {display_name}
        **Confidence:** {format_probability(prediction.confidence)} ({confidence_note})

        {summary}

        ## Image Quality

        {quality_note}

        ## Recommended Next Step

        Please review this result with a qualified clinician, especially if symptoms such as
        pain, discharge, fever, hearing loss, dizziness, or persistent discomfort are present.

        ## Interpretation Caution

        {REPORT_DISCLAIMER}
        """
    ).strip()


def write_markdown_report(report_markdown: str, output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report_markdown, encoding="utf-8")
    return output_path


def write_pdf_report(
    report_markdown: str,
    output_path: str | Path,
    image_path: str | Path | None = None,
) -> Path:
    """Write a simple PDF report using reportlab."""

    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import Image as ReportImage
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    except ImportError as exc:
        raise RuntimeError("reportlab is required to write PDF reports.") from exc

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#11324d")
    styles["Heading2"].textColor = colors.HexColor("#1b4965")

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=42, leftMargin=42)
    story = []

    for raw_line in report_markdown.splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 0.12 * inch))
            continue
        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("- "):
            story.append(Paragraph(f"&bull; {line[2:]}", styles["BodyText"]))
        else:
            line = line.replace("**", "")
            story.append(Paragraph(line, styles["BodyText"]))

    if image_path:
        try:
            with Image.open(image_path) as image:
                width, height = image.size
            max_width = 3.8 * inch
            max_height = 3.0 * inch
            ratio = min(max_width / width, max_height / height)
            story.append(Spacer(1, 0.2 * inch))
            story.append(ReportImage(str(image_path), width=width * ratio, height=height * ratio))
        except Exception:
            pass

    doc.build(story)
    return output_path
