# Review of Previous Approach

The previous final-year project used a classical computer vision pipeline:

1. Standardize image size and format.
2. Segment the tympanic membrane region with GrabCut.
3. Clean the mask with thresholding, opening, closing, and convex hull.
4. Extract Local Binary Pattern texture features.
5. Reduce dimensionality with PCA.
6. Train a Random Forest classifier for normal-vs-abnormal classification.

## What Was Useful

- The clinical motivation was strong and remains relevant.
- The anatomy review and feature table are reusable.
- The project correctly identified image quality and dataset scarcity as major limitations.
- The future scope already pointed toward a GUI, multi-class disease prediction, and report output.

## What Needed To Change

- The old classifier was binary, while the new target is five-class classification.
- Accuracy alone was not enough; medical image work needs per-class recall, F1, and confusion matrix.
- Random splitting across mixed sources can inflate performance if camera or hospital artifacts leak
  into both train and test sets.
- Augmentations such as vertical flips can be clinically questionable for otoscopic anatomy.
- Segmenting away the ear canal can remove evidence for cerumen impaction, which is one of the
  target classes in the new dataset.
- Handcrafted LBP features are now better treated as a baseline, not the primary model.

## What This Rebuild Keeps

- Clinical framing around tympanic membrane assessment.
- Image preprocessing and quality-control thinking.
- Responsible discussion of limitations.
- The report-generation goal.

## What This Rebuild Adds

- Five-class transfer-learning classifier.
- Stratified dataset manifests.
- Validation-based model checkpointing.
- Per-class metrics and confusion matrix export.
- Streamlit app with report generation.
- Grad-CAM visual explanation support.
- Medical scope and model card documentation.

