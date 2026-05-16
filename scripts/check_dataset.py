"""Summarize a raw otoscopic image dataset."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import argparse
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.data import iter_image_paths
from otoai.quality import assess_image_quality, average_quality


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/raw")
    parser.add_argument("--sample-per-class", type=int, default=10)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    paths = iter_image_paths(Path(args.input))
    if not paths:
        raise SystemExit("No images found. Check dataset folder names and file extensions.")

    counts = Counter(label for _path, label, _folder in paths)
    print("Class counts:")
    for label, count in sorted(counts.items()):
        print(f"  {label}: {count}")

    grouped: dict[str, list[Path]] = defaultdict(list)
    for path, label, _folder in paths:
        grouped[label].append(path)

    print("\nImage quality sample:")
    rng = random.Random(42)
    for label, class_paths in sorted(grouped.items()):
        sample = rng.sample(class_paths, k=min(args.sample_per_class, len(class_paths)))
        qualities = [assess_image_quality(path) for path in sample]
        print(f"  {label}: {average_quality(qualities)}")


if __name__ == "__main__":
    main()

