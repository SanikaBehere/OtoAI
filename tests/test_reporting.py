from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.quality import ImageQuality
from otoai.reporting import PredictionResult, build_report_markdown


def test_report_contains_prediction_and_disclaimer():
    prediction = PredictionResult(
        predicted_class="normal",
        confidence=0.91,
        probabilities={
            "normal": 0.91,
            "acute_otitis_media": 0.03,
            "cerumen_impaction": 0.02,
            "chronic_otitis_media": 0.02,
            "myringosclerosis": 0.02,
        },
        model_name="test_model",
    )
    quality = ImageQuality(
        width=500,
        height=500,
        brightness=120.0,
        contrast=45.0,
        sharpness=22.0,
        red_pixel_ratio=0.1,
        yellow_brown_pixel_ratio=0.1,
        notes=("Image quality checks did not flag major technical issues.",),
    )

    report = build_report_markdown("sample.jpg", prediction, quality=quality)

    assert "Normal" in report
    assert "91.0%" in report
    assert "not a definitive medical diagnosis" in report

