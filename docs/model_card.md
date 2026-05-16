# Model Card: OtoAI Classifier

## Model

Default architecture: EfficientNet-B0 with transfer learning.

Alternative supported backbones:

- ResNet-18
- MobileNetV3-Small

## Classes

- acute_otitis_media
- cerumen_impaction
- chronic_otitis_media
- myringosclerosis
- normal

## Training Data

The intended dataset contains 3,000 otoscopic JPEG images from Kaggle, balanced across the
five classes with 600 images per class.

## Inputs

RGB otoscopic image in JPG, JPEG, or PNG format. Images are resized to 224 x 224 and
normalized using ImageNet statistics.

## Outputs

- Predicted class
- Confidence score
- Probability for each class
- Optional Grad-CAM attention overlay
- Structured markdown/PDF report

## Metrics To Report

- Accuracy
- Macro precision, recall, and F1
- Per-class precision, recall, and F1
- Confusion matrix
- Error analysis on clinically important false negatives

## Current Evaluation

Evaluation was performed on a held-out Kaggle test split of 450 images, with 90 images per
class. The current EfficientNet-B0 checkpoint achieved 100.0% accuracy, 100.0% macro F1,
and 100.0% weighted F1. Each class had precision, recall, and F1 of 1.0 on this test split.

Because the result is perfect, it should be treated as a strong in-dataset benchmark rather than
proof of clinical readiness. External validation is required before making real-world claims.

## Limitations

This model should be treated as a prototype until validated on external data and reviewed
with clinical experts. Probability calibration has not yet been added.
