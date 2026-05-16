# OtoAI: Otoscopic Image Classifier and Report Generator

OtoAI is a portfolio-ready machine learning project for classifying otoscopic images into
five clinically relevant image categories:

- Acute Otitis Media
- Cerumen Impaction
- Chronic Otitis Media
- Myringosclerosis
- Normal

The project includes a training pipeline, evaluation scripts, a Streamlit app, Grad-CAM based
visual explanation support, and a structured report generator.

> Medical scope: this is a decision-support and educational project. It is not a certified
> medical device and must not be used as the only basis for diagnosis or treatment.

## Prototype Preview

The working app is implemented in Streamlit, and the UI direction was explored with Google
Stitch as a clinical dashboard prototype.

![OtoAI dashboard prototype](assets/otoai_dashboard.png)

![OtoAI report prototype](assets/otoai_report_screen.png)

## Project Structure

```text
app/                    Streamlit app
configs/                Project configuration
data/raw/               Local dataset folder, not committed
data/processed/         Generated train/val/test manifests, not committed
docs/                   Model card, CV notes, medical scope
models/                 Trained checkpoints, not committed
reports/                Generated evaluation and patient-style reports
scripts/                CLI entry points
src/otoai/              Reusable package code
tests/                  Lightweight tests
```

## Dataset Layout

Place or extract the Kaggle dataset into `data/raw` using one folder per class. Folder names
can be human readable; the preparation script maps common variants.

```text
data/raw/
  Acute Otitis Media/
  Cerumen Impaction/
  Chronic Otitis Media/
  Myringosclerosis/
  Normal/
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Workflow

1. Create stratified train/validation/test manifests:

```bash
python scripts/prepare_dataset.py --input data/raw --output data/processed
```

2. Train the classifier:

```bash
python scripts/train.py --config configs/default.toml
```

3. Evaluate the best checkpoint:

```bash
python scripts/evaluate.py --config configs/default.toml --checkpoint models/best_model.pt
```

4. Run the app:

```bash
streamlit run app/streamlit_app.py
```

5. Predict a single image and generate a report:

```bash
python scripts/predict.py --checkpoint models/best_model.pt --image path/to/image.jpg
```

## Current Results

On the held-out Kaggle test split, the trained EfficientNet-B0 checkpoint achieved:

- Accuracy: 100.0%
- Macro F1: 100.0%
- Weighted F1: 100.0%
- Test images: 450, with 90 images per class

The confusion matrix showed 90/90 correct predictions for each class. These results are
promising for a portfolio prototype, but they should be interpreted carefully until the model is
validated on external images from a different source, camera, or clinical setting.

## What Makes This CV-Ready

- End-to-end ML workflow from dataset preparation to deployment-style UI.
- Transfer learning with a modern CNN backbone.
- Patient-style report generation with confidence and image quality notes.
- Evaluation artifacts: confusion matrix, per-class precision/recall/F1, and JSON metrics.
- Clear medical limitations and responsible AI framing.
