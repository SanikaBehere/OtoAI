"""Configuration loading for OtoAI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class PathConfig:
    raw_data_dir: Path
    processed_dir: Path
    model_dir: Path
    reports_dir: Path


@dataclass(frozen=True)
class DataConfig:
    image_extensions: tuple[str, ...]
    train_ratio: float
    val_ratio: float
    test_ratio: float


@dataclass(frozen=True)
class TrainingConfig:
    model_name: str
    image_size: int
    batch_size: int
    epochs: int
    learning_rate: float
    weight_decay: float
    num_workers: int
    pretrained: bool
    early_stopping_patience: int


@dataclass(frozen=True)
class ProjectConfig:
    name: str
    seed: int
    paths: PathConfig
    data: DataConfig
    classes: tuple[str, ...]
    training: TrainingConfig


def _resolve(base_dir: Path, path_value: str) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return (base_dir / path).resolve()


def load_config(config_path: str | Path = "configs/default.toml") -> ProjectConfig:
    """Load a TOML config file."""

    config_path = Path(config_path).resolve()
    base_dir = config_path.parent.parent
    with config_path.open("rb") as file:
        raw = tomllib.load(file)

    return ProjectConfig(
        name=raw["project"]["name"],
        seed=int(raw["project"]["seed"]),
        paths=PathConfig(
            raw_data_dir=_resolve(base_dir, raw["paths"]["raw_data_dir"]),
            processed_dir=_resolve(base_dir, raw["paths"]["processed_dir"]),
            model_dir=_resolve(base_dir, raw["paths"]["model_dir"]),
            reports_dir=_resolve(base_dir, raw["paths"]["reports_dir"]),
        ),
        data=DataConfig(
            image_extensions=tuple(raw["data"]["image_extensions"]),
            train_ratio=float(raw["data"]["train_ratio"]),
            val_ratio=float(raw["data"]["val_ratio"]),
            test_ratio=float(raw["data"]["test_ratio"]),
        ),
        classes=tuple(raw["classes"]["names"]),
        training=TrainingConfig(
            model_name=raw["training"]["model_name"],
            image_size=int(raw["training"]["image_size"]),
            batch_size=int(raw["training"]["batch_size"]),
            epochs=int(raw["training"]["epochs"]),
            learning_rate=float(raw["training"]["learning_rate"]),
            weight_decay=float(raw["training"]["weight_decay"]),
            num_workers=int(raw["training"]["num_workers"]),
            pretrained=bool(raw["training"]["pretrained"]),
            early_stopping_patience=int(raw["training"]["early_stopping_patience"]),
        ),
    )

