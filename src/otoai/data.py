"""Dataset preparation utilities."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import csv
import hashlib
import random
import re
import shutil

from otoai.constants import CLASS_ALIASES, CLASS_NAMES


@dataclass(frozen=True)
class ImageRecord:
    path: Path
    label: str
    split: str
    source_folder: str
    file_name: str
    sha256: str = ""


def normalize_label(folder_name: str) -> str | None:
    key = re.sub(r"[^a-z0-9]+", " ", folder_name.strip().lower())
    key = " ".join(key.split())
    return CLASS_ALIASES.get(key) or CLASS_ALIASES.get(key.replace(" ", ""))


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def find_class_folders(input_dir: str | Path) -> dict[str, Path]:
    input_dir = Path(input_dir)
    class_folders: dict[str, Path] = {}
    for child in input_dir.iterdir():
        if not child.is_dir():
            continue
        label = normalize_label(child.name)
        if label:
            class_folders[label] = child
    return class_folders


def iter_image_paths(
    input_dir: str | Path,
    extensions: tuple[str, ...] = (".jpg", ".jpeg", ".png"),
) -> list[tuple[Path, str, str]]:
    """Return tuples of image path, normalized label, and source folder name."""

    class_folders = find_class_folders(input_dir)
    records: list[tuple[Path, str, str]] = []
    extensions = tuple(ext.lower() for ext in extensions)

    for label in CLASS_NAMES:
        folder = class_folders.get(label)
        if not folder:
            continue
        for path in folder.rglob("*"):
            if path.is_file() and path.suffix.lower() in extensions:
                records.append((path.resolve(), label, folder.name))
    return records


def stratified_split(
    image_paths: list[tuple[Path, str, str]],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> list[ImageRecord]:
    """Split paths per class so class balance is preserved across splits."""

    grouped: dict[str, list[tuple[Path, str]]] = defaultdict(list)
    for path, label, source_folder in image_paths:
        grouped[label].append((path, source_folder))

    rng = random.Random(seed)
    records: list[ImageRecord] = []
    for label, items in grouped.items():
        rng.shuffle(items)
        n_total = len(items)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)

        split_items = [
            ("train", items[:n_train]),
            ("val", items[n_train : n_train + n_val]),
            ("test", items[n_train + n_val :]),
        ]
        for split, split_paths in split_items:
            for path, source_folder in split_paths:
                records.append(
                    ImageRecord(
                        path=path,
                        label=label,
                        split=split,
                        source_folder=source_folder,
                        file_name=path.name,
                    )
                )
    rng.shuffle(records)
    return records


def dedupe_records(records: list[ImageRecord]) -> tuple[list[ImageRecord], int]:
    seen: set[str] = set()
    deduped: list[ImageRecord] = []
    skipped = 0
    for record in records:
        digest = sha256_file(record.path)
        if digest in seen:
            skipped += 1
            continue
        seen.add(digest)
        deduped.append(
            ImageRecord(
                path=record.path,
                label=record.label,
                split=record.split,
                source_folder=record.source_folder,
                file_name=record.file_name,
                sha256=digest,
            )
        )
    return deduped, skipped


def copy_records(records: list[ImageRecord], output_dir: str | Path) -> list[ImageRecord]:
    """Copy images into data/processed/images/split/class and update paths."""

    output_dir = Path(output_dir)
    copied: list[ImageRecord] = []
    for index, record in enumerate(records):
        target_dir = output_dir / "images" / record.split / record.label
        target_dir.mkdir(parents=True, exist_ok=True)
        target_name = f"{index:05d}_{record.path.name}"
        target_path = target_dir / target_name
        shutil.copy2(record.path, target_path)
        copied.append(
            ImageRecord(
                path=target_path.resolve(),
                label=record.label,
                split=record.split,
                source_folder=record.source_folder,
                file_name=target_name,
                sha256=record.sha256,
            )
        )
    return copied


def write_manifests(records: list[ImageRecord], output_dir: str | Path) -> dict[str, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_paths = {
        "all": output_dir / "manifest.csv",
        "train": output_dir / "train.csv",
        "val": output_dir / "val.csv",
        "test": output_dir / "test.csv",
    }

    fieldnames = ["path", "label", "split", "source_folder", "file_name", "sha256"]
    for split_name, manifest_path in manifest_paths.items():
        rows = records if split_name == "all" else [record for record in records if record.split == split_name]
        with manifest_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for record in rows:
                writer.writerow(
                    {
                        "path": str(record.path),
                        "label": record.label,
                        "split": record.split,
                        "source_folder": record.source_folder,
                        "file_name": record.file_name,
                        "sha256": record.sha256,
                    }
                )
    return manifest_paths


def load_manifest(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def summarize_records(records: list[ImageRecord] | list[dict[str, str]]) -> dict[str, dict[str, int]]:
    summary: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for record in records:
        label = record.label if isinstance(record, ImageRecord) else record["label"]
        split = record.split if isinstance(record, ImageRecord) else record["split"]
        summary[split][label] += 1
    return {split: dict(counts) for split, counts in summary.items()}
