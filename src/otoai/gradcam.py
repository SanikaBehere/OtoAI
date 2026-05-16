"""Grad-CAM visual explanations for CNN predictions."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from otoai.modeling import get_gradcam_target_layer, get_transforms
from otoai.predict import load_checkpoint


def generate_gradcam(
    checkpoint_path: str | Path,
    image_path: str | Path,
    output_path: str | Path,
    target_class_index: int | None = None,
) -> Path:
    """Generate a Grad-CAM overlay for a trained checkpoint."""

    import numpy as np
    import torch
    import torch.nn.functional as functional

    model, checkpoint, device = load_checkpoint(checkpoint_path)
    target_layer = get_gradcam_target_layer(model, checkpoint["model_name"])
    activations = []
    gradients = []

    def forward_hook(_module, _input, output):
        activations.append(output.detach())

    def backward_hook(_module, _grad_input, grad_output):
        gradients.append(grad_output[0].detach())

    handle_forward = target_layer.register_forward_hook(forward_hook)
    handle_backward = target_layer.register_full_backward_hook(backward_hook)

    transform = get_transforms(int(checkpoint["image_size"]), train=False)
    original = Image.open(image_path).convert("RGB")
    tensor = transform(original).unsqueeze(0).to(device)

    logits = model(tensor)
    class_index = int(target_class_index) if target_class_index is not None else int(logits.argmax(dim=1).item())
    model.zero_grad(set_to_none=True)
    logits[0, class_index].backward()

    handle_forward.remove()
    handle_backward.remove()

    activation = activations[0]
    gradient = gradients[0]
    weights = gradient.mean(dim=(2, 3), keepdim=True)
    cam = (weights * activation).sum(dim=1, keepdim=True)
    cam = functional.relu(cam)
    cam = functional.interpolate(cam, size=original.size[::-1], mode="bilinear", align_corners=False)
    cam = cam.squeeze().detach().cpu().numpy()
    cam = (cam - cam.min()) / max(cam.max() - cam.min(), 1e-8)

    heatmap = np.uint8(255 * cam)
    heatmap_image = Image.fromarray(heatmap, mode="L").convert("RGBA")
    heatmap_image.putalpha(Image.fromarray(np.uint8(120 * cam), mode="L"))

    red_layer = Image.new("RGBA", original.size, (220, 60, 35, 0))
    red_layer.putalpha(heatmap_image.getchannel("A"))
    overlay = Image.alpha_composite(original.convert("RGBA"), red_layer)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    overlay.convert("RGB").save(output_path)
    return output_path

