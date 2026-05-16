from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.data import normalize_label, stratified_split


def test_label_aliases():
    assert normalize_label("Acute Otitis Media") == "acute_otitis_media"
    assert normalize_label("Cerumen_Impaction") == "cerumen_impaction"
    assert normalize_label("Normal (Healthy cases)") == "normal"
    assert normalize_label("healthy") == "normal"


def test_stratified_split_preserves_records():
    records = []
    for label in ["normal", "cerumen_impaction"]:
        for index in range(10):
            records.append((Path(f"{label}_{index}.jpg"), label, label))

    split = stratified_split(records, train_ratio=0.7, val_ratio=0.1, seed=1)

    assert len(split) == 20
    assert sum(record.split == "train" for record in split) == 14
    assert sum(record.split == "val" for record in split) == 2
    assert sum(record.split == "test" for record in split) == 4
