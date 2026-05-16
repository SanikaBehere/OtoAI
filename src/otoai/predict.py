"""Single-image prediction helpers."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from otoai.checkpointing import load_torch_checkpoint
from otoai.modeling import create_model, get_transforms
from otoai.reporting import PredictionResult


def load_checkpoint(checkpoint_path: str | Path, device: str | None = None):
    import torch

    checkpoint_path = Path(checkpoint_path)
    selected_device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
    checkpoint = load_torch_checkpoint(checkpoint_path, map_location=selected_device)
    class_names = list(checkpoint["class_names"])
    model = create_model(
        checkpoint["model_name"],
        num_classes=len(class_names),
        pretrained=False,
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(selected_device)
    model.eval()
    return model, checkpoint, selected_device


def predict_image(
    checkpoint_path: str | Path,
    image_path: str | Path,
    device: str | None = None,
) -> PredictionResult:
    import torch

    model, checkpoint, selected_device = load_checkpoint(checkpoint_path, device=device)
    transform = get_transforms(int(checkpoint["image_size"]), train=False)
    image = Image.open(image_path).convert("RGB")
    tensor = transform(image).unsqueeze(0).to(selected_device)

    with torch.no_grad():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1).squeeze(0).detach().cpu().tolist()

    class_names = list(checkpoint["class_names"])
    indexed_probabilities = dict(zip(class_names, probabilities))
    predicted_index = max(range(len(probabilities)), key=lambda index: probabilities[index])
    predicted_class = class_names[predicted_index]

    return PredictionResult(
        predicted_class=predicted_class,
        confidence=float(probabilities[predicted_index]),
        probabilities=indexed_probabilities,
        model_name=str(checkpoint["model_name"]),
    )
