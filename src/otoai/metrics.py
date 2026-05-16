"""Evaluation metrics without a hard dependency on scikit-learn."""

from __future__ import annotations

from pathlib import Path
import csv
import json


def confusion_matrix(
    y_true: list[int],
    y_pred: list[int],
    num_classes: int,
) -> list[list[int]]:
    matrix = [[0 for _ in range(num_classes)] for _ in range(num_classes)]
    for true_label, pred_label in zip(y_true, y_pred):
        matrix[true_label][pred_label] += 1
    return matrix


def classification_report(
    y_true: list[int],
    y_pred: list[int],
    class_names: list[str],
) -> dict[str, object]:
    matrix = confusion_matrix(y_true, y_pred, len(class_names))
    total = max(len(y_true), 1)
    correct = sum(matrix[index][index] for index in range(len(class_names)))

    per_class: dict[str, dict[str, float | int]] = {}
    macro_precision = 0.0
    macro_recall = 0.0
    macro_f1 = 0.0
    weighted_f1 = 0.0

    for index, class_name in enumerate(class_names):
        true_positive = matrix[index][index]
        false_positive = sum(matrix[row][index] for row in range(len(class_names))) - true_positive
        false_negative = sum(matrix[index][col] for col in range(len(class_names))) - true_positive
        support = sum(matrix[index])

        precision = true_positive / max(true_positive + false_positive, 1)
        recall = true_positive / max(true_positive + false_negative, 1)
        f1 = 2 * precision * recall / max(precision + recall, 1e-12)

        macro_precision += precision
        macro_recall += recall
        macro_f1 += f1
        weighted_f1 += f1 * support

        per_class[class_name] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": support,
        }

    n_classes = max(len(class_names), 1)
    return {
        "accuracy": round(correct / total, 4),
        "macro_precision": round(macro_precision / n_classes, 4),
        "macro_recall": round(macro_recall / n_classes, 4),
        "macro_f1": round(macro_f1 / n_classes, 4),
        "weighted_f1": round(weighted_f1 / total, 4),
        "per_class": per_class,
        "confusion_matrix": matrix,
        "class_names": class_names,
    }


def save_metrics(report: dict[str, object], output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return output_path


def save_confusion_matrix_csv(
    matrix: list[list[int]],
    class_names: list[str],
    output_path: str | Path,
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["actual/predicted", *class_names])
        for class_name, row in zip(class_names, matrix):
            writer.writerow([class_name, *row])
    return output_path

