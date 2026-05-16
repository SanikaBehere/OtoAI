"""Prepare train/validation/test manifests from class folders."""

from __future__ import annotations

from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.config import load_config
from otoai.data import copy_records, dedupe_records, iter_image_paths, stratified_split, summarize_records, write_manifests


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/default.toml")
    parser.add_argument("--input", default=None, help="Dataset root with one folder per class.")
    parser.add_argument("--output", default=None, help="Output folder for manifests.")
    parser.add_argument("--copy", action="store_true", help="Copy images into data/processed/images.")
    parser.add_argument("--dedupe", action="store_true", help="Skip exact duplicate images by SHA-256.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    input_dir = Path(args.input).resolve() if args.input else config.paths.raw_data_dir
    output_dir = Path(args.output).resolve() if args.output else config.paths.processed_dir

    image_paths = iter_image_paths(input_dir, config.data.image_extensions)
    if not image_paths:
        raise SystemExit(
            f"No images found in {input_dir}. Expected class folders such as "
            "'Acute Otitis Media', 'Cerumen Impaction', 'Chronic Otitis Media', "
            "'Myringosclerosis', and 'Normal'."
        )

    records = stratified_split(
        image_paths,
        train_ratio=config.data.train_ratio,
        val_ratio=config.data.val_ratio,
        seed=config.seed,
    )

    skipped = 0
    if args.dedupe:
        records, skipped = dedupe_records(records)

    if args.copy:
        records = copy_records(records, output_dir)

    manifest_paths = write_manifests(records, output_dir)
    summary = summarize_records(records)

    print(f"Input: {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Images: {len(records)}")
    if skipped:
        print(f"Exact duplicates skipped: {skipped}")
    print("Split summary:")
    for split, counts in summary.items():
        print(f"  {split}: {counts}")
    print("Manifests:")
    for name, path in manifest_paths.items():
        print(f"  {name}: {path}")


if __name__ == "__main__":
    main()

