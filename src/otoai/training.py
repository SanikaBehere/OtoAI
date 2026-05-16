"""Training and evaluation loops."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import csv
import random
import time

from PIL import Image

from otoai.checkpointing import load_torch_checkpoint, make_serializable
from otoai.config import ProjectConfig
from otoai.metrics import classification_report, save_confusion_matrix_csv, save_metrics
from otoai.modeling import create_model, get_transforms


class ManifestImageDataset:
    """Torch-compatible dataset backed by a CSV manifest."""

    def __init__(self, manifest_path: str | Path, class_names: list[str], transform=None):
        self.manifest_path = Path(manifest_path)
        self.class_names = class_names
        self.class_to_idx = {class_name: index for index, class_name in enumerate(class_names)}
        self.transform = transform
        with self.manifest_path.open("r", newline="", encoding="utf-8") as file:
            self.rows = list(csv.DictReader(file))

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int):
        row = self.rows[index]
        image = Image.open(row["path"]).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, self.class_to_idx[row["label"]]


def set_seed(seed: int) -> None:
    random.seed(seed)
    try:
        import numpy as np
        import torch

        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def _run_epoch(model, loader, criterion, optimizer, device, train: bool) -> dict[str, float | list[int]]:
    import torch

    model.train(train)
    total_loss = 0.0
    y_true: list[int] = []
    y_pred: list[int] = []

    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        if train:
            optimizer.zero_grad(set_to_none=True)

        with torch.set_grad_enabled(train):
            logits = model(images)
            loss = criterion(logits, labels)
            if train:
                loss.backward()
                optimizer.step()

        total_loss += loss.item() * images.size(0)
        preds = logits.argmax(dim=1)
        y_true.extend(labels.detach().cpu().tolist())
        y_pred.extend(preds.detach().cpu().tolist())

    avg_loss = total_loss / max(len(loader.dataset), 1)
    accuracy = sum(t == p for t, p in zip(y_true, y_pred)) / max(len(y_true), 1)
    return {"loss": avg_loss, "accuracy": accuracy, "y_true": y_true, "y_pred": y_pred}


def train_model(config: ProjectConfig) -> Path:
    """Train the configured model and save the best checkpoint."""

    import torch
    from torch.utils.data import DataLoader

    set_seed(config.seed)
    class_names = list(config.classes)
    train_csv = config.paths.processed_dir / "train.csv"
    val_csv = config.paths.processed_dir / "val.csv"

    if not train_csv.exists() or not val_csv.exists():
        raise FileNotFoundError("Run scripts/prepare_dataset.py before training.")

    train_dataset = ManifestImageDataset(
        train_csv,
        class_names=class_names,
        transform=get_transforms(config.training.image_size, train=True),
    )
    val_dataset = ManifestImageDataset(
        val_csv,
        class_names=class_names,
        transform=get_transforms(config.training.image_size, train=False),
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=config.training.batch_size,
        shuffle=True,
        num_workers=config.training.num_workers,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=config.training.batch_size,
        shuffle=False,
        num_workers=config.training.num_workers,
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = create_model(
        config.training.model_name,
        num_classes=len(class_names),
        pretrained=config.training.pretrained,
    ).to(device)

    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.training.learning_rate,
        weight_decay=config.training.weight_decay,
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", patience=2)

    config.paths.model_dir.mkdir(parents=True, exist_ok=True)
    config.paths.reports_dir.mkdir(parents=True, exist_ok=True)

    best_val_f1 = -1.0
    epochs_without_improvement = 0
    history: list[dict[str, float | int]] = []
    checkpoint_path = config.paths.model_dir / "best_model.pt"

    for epoch in range(1, config.training.epochs + 1):
        start_time = time.time()
        train_result = _run_epoch(model, train_loader, criterion, optimizer, device, train=True)
        val_result = _run_epoch(model, val_loader, criterion, optimizer, device, train=False)

        val_report = classification_report(
            val_result["y_true"],
            val_result["y_pred"],
            class_names,
        )
        val_f1 = float(val_report["macro_f1"])
        scheduler.step(val_f1)

        epoch_record = {
            "epoch": epoch,
            "train_loss": round(float(train_result["loss"]), 4),
            "train_accuracy": round(float(train_result["accuracy"]), 4),
            "val_loss": round(float(val_result["loss"]), 4),
            "val_accuracy": round(float(val_result["accuracy"]), 4),
            "val_macro_f1": round(val_f1, 4),
            "seconds": round(time.time() - start_time, 2),
        }
        history.append(epoch_record)
        print(epoch_record)

        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            epochs_without_improvement = 0
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "class_names": class_names,
                    "model_name": config.training.model_name,
                    "image_size": config.training.image_size,
                    "pretrained": config.training.pretrained,
                    "metrics": val_report,
                    "config": make_serializable(asdict(config)),
                },
                checkpoint_path,
            )
        else:
            epochs_without_improvement += 1

        if epochs_without_improvement >= config.training.early_stopping_patience:
            print("Early stopping triggered.")
            break

    save_metrics({"history": history, "best_val_macro_f1": best_val_f1}, config.paths.reports_dir / "training_history.json")
    return checkpoint_path


def evaluate_checkpoint(config: ProjectConfig, checkpoint_path: str | Path, split: str = "test") -> dict[str, object]:
    """Evaluate a saved checkpoint on a manifest split."""

    import torch
    from torch.utils.data import DataLoader

    checkpoint_path = Path(checkpoint_path)
    checkpoint = load_torch_checkpoint(checkpoint_path, map_location="cpu")
    class_names = list(checkpoint["class_names"])
    manifest_path = config.paths.processed_dir / f"{split}.csv"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    dataset = ManifestImageDataset(
        manifest_path,
        class_names=class_names,
        transform=get_transforms(int(checkpoint["image_size"]), train=False),
    )
    loader = DataLoader(dataset, batch_size=config.training.batch_size, shuffle=False, num_workers=config.training.num_workers)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = create_model(
        checkpoint["model_name"],
        num_classes=len(class_names),
        pretrained=False,
    ).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])

    criterion = torch.nn.CrossEntropyLoss()
    result = _run_epoch(model, loader, criterion, optimizer=None, device=device, train=False)
    report = classification_report(result["y_true"], result["y_pred"], class_names)

    output_prefix = config.paths.reports_dir / f"{split}_evaluation"
    save_metrics(report, output_prefix.with_suffix(".json"))
    save_confusion_matrix_csv(report["confusion_matrix"], class_names, output_prefix.with_suffix(".csv"))
    return report
