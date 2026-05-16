"""Predict one otoscopic image and generate a report."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.predict import predict_image
from otoai.quality import assess_image_quality
from otoai.reporting import build_report_markdown, write_markdown_report, write_pdf_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", default="models/best_model.pt")
    parser.add_argument("--image", required=True)
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--pdf", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    image_path = Path(args.image).resolve()
    output_dir = Path(args.output_dir).resolve()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    prediction = predict_image(args.checkpoint, image_path)
    quality = assess_image_quality(image_path)
    report = build_report_markdown(str(image_path), prediction, quality=quality)

    markdown_path = output_dir / f"prediction_report_{timestamp}.md"
    write_markdown_report(report, markdown_path)
    print(report)
    print(f"\nMarkdown report: {markdown_path}")

    if args.pdf:
        pdf_path = output_dir / f"prediction_report_{timestamp}.pdf"
        write_pdf_report(report, pdf_path, image_path=image_path)
        print(f"PDF report: {pdf_path}")


if __name__ == "__main__":
    main()

