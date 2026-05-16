"""Model construction and image transforms."""

from __future__ import annotations


def create_model(model_name: str, num_classes: int, pretrained: bool = True):
    """Create a torchvision classifier and replace the final layer."""

    import torch.nn as nn
    from torchvision import models

    if model_name == "efficientnet_b0":
        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        model = models.efficientnet_b0(weights=weights)
        in_features = model.classifier[1].in_features
        model.classifier[1] = nn.Linear(in_features, num_classes)
        return model

    if model_name == "resnet18":
        weights = models.ResNet18_Weights.DEFAULT if pretrained else None
        model = models.resnet18(weights=weights)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
        return model

    if model_name == "mobilenet_v3_small":
        weights = models.MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
        model = models.mobilenet_v3_small(weights=weights)
        in_features = model.classifier[-1].in_features
        model.classifier[-1] = nn.Linear(in_features, num_classes)
        return model

    raise ValueError(f"Unsupported model_name: {model_name}")


def get_transforms(image_size: int, train: bool):
    """Return torchvision transforms for training or evaluation."""

    from torchvision import transforms

    if train:
        return transforms.Compose(
            [
                transforms.Resize((image_size, image_size)),
                transforms.RandomRotation(degrees=10),
                transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.08),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )

    return transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )


def get_gradcam_target_layer(model, model_name: str):
    if model_name == "efficientnet_b0":
        return model.features[-1]
    if model_name == "resnet18":
        return model.layer4[-1]
    if model_name == "mobilenet_v3_small":
        return model.features[-1]
    raise ValueError(f"Unsupported model_name for Grad-CAM: {model_name}")

