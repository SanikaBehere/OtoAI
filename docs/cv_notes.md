# CV Notes

## Project Title

AI-Assisted Otoscopic Image Classification and Report Generation

## Resume Bullets

- Built an end-to-end medical imaging ML prototype to classify otoscopic images into five
  conditions: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis,
  and Normal.
- Developed a reproducible PyTorch training pipeline with stratified dataset splitting,
  transfer learning, validation-based checkpointing, and per-class evaluation metrics.
- Created a Streamlit interface for image upload, prediction confidence display, Grad-CAM
  visual explanation, image quality checks, and PDF report generation.
- Achieved 100.0% accuracy and macro F1 on a held-out 450-image Kaggle test split, while
  documenting the need for external validation before clinical use.
- Added responsible-AI documentation including medical scope, model card, dataset risks,
  and limitations for clinical decision-support use.

## GitHub Description

End-to-end AI-assisted otoscopic image classifier with PyTorch, Streamlit, Grad-CAM, and
automated report generation for five tympanic membrane / ear canal image categories.

## Interview Talking Points

- Why a multi-class CNN is more appropriate than the older normal-vs-abnormal Random Forest
  baseline.
- Why per-class recall and confusion matrix matter more than accuracy alone in medical imaging.
- How Grad-CAM helps inspect whether the model is focusing on plausible anatomy.
- Why cerumen impaction should not be removed during ROI preprocessing because obstruction is
  clinically meaningful.
- How external validation and probability calibration would make the system safer.
