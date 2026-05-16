from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.metrics import classification_report


def test_classification_report_basic_counts():
    report = classification_report(
        y_true=[0, 0, 1, 1, 2],
        y_pred=[0, 1, 1, 1, 2],
        class_names=["a", "b", "c"],
    )

    assert report["accuracy"] == 0.8
    assert report["confusion_matrix"] == [
        [1, 1, 0],
        [0, 2, 0],
        [0, 0, 1],
    ]
    assert report["per_class"]["a"]["recall"] == 0.5

