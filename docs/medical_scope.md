# Medical Scope and Safety Notes

OtoAI is an educational and decision-support prototype. It is not a certified medical device,
not a replacement for an ENT specialist, and not a standalone diagnostic tool.

## Intended Use

- Classify otoscopic images into five predefined image categories.
- Provide model confidence and class probability outputs.
- Generate a structured report for documentation and review.
- Support learning, triage research, and portfolio demonstration.

## Out of Scope

- Treatment recommendation.
- Emergency decision-making.
- Diagnosis without history, symptoms, examination, and clinician review.
- Use on images outside the trained domain without validation.

## Key Risks

- Dataset bias from a single source or camera setup.
- Poor image quality, wax obstruction, blur, or lighting artifacts.
- Similar visual appearance across disease classes.
- Inflated performance if duplicate or augmented images leak across splits.
- Overconfident predictions from uncalibrated neural networks.

## Safer Evaluation Plan

- Keep a locked test set that is never used for training.
- Report per-class precision, recall, F1, and confusion matrix.
- Review false negatives and false positives manually.
- Test on an external dataset from another source before making clinical claims.
- Add uncertainty language to reports when confidence is low.

