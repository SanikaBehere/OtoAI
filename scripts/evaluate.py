"""Evaluate a trained OtoAI checkpoint."""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from otoai.config import load_config
from otoai.training import evaluate_checkpoint


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/default.toml")
    parser.add_argument("--checkpoint", default="models/best_model.pt")
    parser.add_argument("--split", default="test", choices=["train", "val", "test"])
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    report = evaluate_checkpoint(config, args.checkpoint, split=args.split)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

