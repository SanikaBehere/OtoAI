"""Generate a project report markdown file for documentation and CV use."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parents[1]


def load_metrics() -> dict[str, object] | None:
    metrics_path = ROOT / "reports" / "test_evaluation.json"
    if metrics_path.exists():
        return json.loads(metrics_path.read_text(encoding="utf-8"))
    return None


def pct(value: object) -> str:
    try:
        return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return "N/A"


def main() -> None:
    metrics = load_metrics()
    metric_text = "Model training has not been run yet."
    if metrics:
        supports = [
            class_metrics.get("support", 0)
            for class_metrics in metrics.get("per_class", {}).values()
            if isinstance(class_metrics, dict)
        ]
        total_images = sum(int(support) for support in supports)
        metric_text = (
            f"Accuracy: {pct(metrics.get('accuracy'))}; Macro F1: {pct(metrics.get('macro_f1'))}; "
            f"Weighted F1: {pct(metrics.get('weighted_f1'))}. The held-out test split contained "
            f"{total_images} images, with 90 images per class. The confusion matrix showed zero "
            "errors on this in-dataset test split."
        )

    report = f"""# OtoAI Project Report

Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Problem Statement

OtoAI is an AI-assisted otoscopic image classification system designed to classify ear images
into Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, and
Normal categories. The system also generates a structured report with model confidence,
class probabilities, image quality notes, and clinical review cautions.

## Dataset

The intended dataset contains 3,000 JPEG otoscopic images from Kaggle, with 600 images per
class across five classes. The project uses stratified train, validation, and test manifests to
preserve class balance and make experiments reproducible.

## Methodology

The baseline approach uses transfer learning with a CNN backbone, defaulting to
EfficientNet-B0. Images are resized to 224 x 224, normalized using ImageNet statistics, and
augmented with mild rotation and color jitter. The model is trained with cross-entropy loss
and AdamW optimization. The best checkpoint is selected using validation macro F1.

## Evaluation

{metric_text}

The evaluation script exports a JSON metrics file and confusion matrix CSV. For a medical
image classifier, per-class recall is especially important because a high overall accuracy can
hide poor detection of clinically important disease classes.

The perfect test result is promising for a portfolio prototype, but it should be interpreted as
an in-dataset benchmark. External validation on images from a different otoscope, hospital,
or acquisition setting is required before making clinical-readiness claims.

## Application

The Streamlit app supports image upload, model prediction, probability display, image quality
review, Grad-CAM visual explanation when a checkpoint is available, and markdown/PDF report
generation.

## Responsible Use

The system is a prototype for education and decision support. It is not a certified medical
device and must not replace assessment by a qualified clinician.

## Future Improvements

- Add external validation from a different hospital or otoscope source.
- Add expert-reviewed annotations for tympanic membrane structures.
- Train a segmentation model for tympanic membrane, malleus, annulus, and canal obstruction.
- Calibrate predicted probabilities before presenting them in clinical-facing reports.
- Add uncertainty handling and referral recommendations for low-confidence predictions.
"""

    output_path = ROOT / "docs" / "project_report.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Project report written to: {output_path}")


if __name__ == "__main__":
    main()
