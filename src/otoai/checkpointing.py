"""Checkpoint compatibility helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def make_serializable(value: Any) -> Any:
    """Convert checkpoint metadata to types that are safe to pickle/load."""

    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {key: make_serializable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [make_serializable(item) for item in value]
    return value


def load_torch_checkpoint(checkpoint_path: str | Path, map_location=None) -> dict[str, Any]:
    """Load a trusted local OtoAI checkpoint across PyTorch versions.

    PyTorch 2.6 changed torch.load to default to weights_only=True. OtoAI checkpoints
    contain model metadata as well as tensors, so trusted local checkpoints need
    weights_only=False.
    """

    import torch

    try:
        return torch.load(checkpoint_path, map_location=map_location, weights_only=False)
    except TypeError:
        return torch.load(checkpoint_path, map_location=map_location)

