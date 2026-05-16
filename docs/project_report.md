# OtoAI Project Report

Generated: 2026-05-16 00:32

## Problem Statement

OtoAI is an AI-assisted otoscopic image classification system designed to classify ear images
into Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, and
Normal categories. The system also generates a structured report with model confidence,
class probabilities, image quality notes, and clinical review cautions.

## Dataset

The intended dataset contains 3,000 JPEG otoscopic images from Kaggle, with 600 images per
class across five classes. The project uses stratified train, validation, and test manifests to
preserve class balance and make experiments reproducible.

## Methodology

The baseline approach uses transfer learning with a CNN backbone, defaulting to
EfficientNet-B0. Images are resized to 224 x 224, normalized using ImageNet statistics, and
augmented with mild rotation and color jitter. The model is trained with cross-entropy loss
and AdamW optimization. The best checkpoint is selected using validation macro F1.

## Evaluation

Accuracy: 100.0%; Macro F1: 100.0%; Weighted F1: 100.0%. The held-out test split contained 450 images, with 90 images per class. The confusion matrix showed zero errors on this in-dataset test split.

The evaluation script exports a JSON metrics file and confusion matrix CSV. For a medical
image classifier, per-class recall is especially important because a high overall accuracy can
hide poor detection of clinically important disease classes.

The perfect test result is promising for a portfolio prototype, but it should be interpreted as
an in-dataset benchmark. External validation on images from a different otoscope, hospital,
or acquisition setting is required before making clinical-readiness claims.

## Application

The Streamlit app supports image upload, model prediction, probability display, image quality
review, Grad-CAM visual explanation when a checkpoint is available, and markdown/PDF report
generation.

## UI Prototype

The interface direction was explored using Google Stitch. The exported screens define a
clinical dashboard style with a left navigation rail, upload panel, image preview, probability
cards, image quality checks, Grad-CAM/model attention preview, report generation, and history
table. Prototype screenshots are stored in `assets/otoai_dashboard.png` and
`assets/otoai_report_screen.png`.

## Responsible Use

The system is a prototype for education and decision support. It is not a certified medical
device and must not replace assessment by a qualified clinician.

## Future Improvements

- Add external validation from a different hospital or otoscope source.
- Add expert-reviewed annotations for tympanic membrane structures.
- Train a segmentation model for tympanic membrane, malleus, annulus, and canal obstruction.
- Calibrate predicted probabilities before presenting them in clinical-facing reports.
- Add uncertainty handling and referral recommendations for low-confidence predictions.
