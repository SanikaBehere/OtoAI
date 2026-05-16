"""Streamlit interface for OtoAI."""

from __future__ import annotations

import importlib
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st

from otoai.constants import DISPLAY_NAMES
from otoai.predict import predict_image
from otoai.quality import assess_image_quality
import otoai.reporting as reporting


reporting = importlib.reload(reporting)


st.set_page_config(page_title="OtoAI", page_icon="O", layout="wide")

st.markdown(
    """
    <style>
    .prediction-card {
        border: 1px solid #c9d7e8;
        border-left: 6px solid #006194;
        background: #f4f9ff;
        border-radius: 8px;
        padding: 18px 20px;
        margin: 8px 0 14px 0;
    }
    .prediction-label {
        color: #3f4850;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .prediction-name {
        color: #0b1c30;
        font-size: 30px;
        line-height: 1.2;
        font-weight: 800;
    }
    .prediction-confidence {
        color: #006a61;
        font-size: 15px;
        font-weight: 700;
        margin-top: 6px;
    }
    .caution-box {
        border: 1px solid #ffb875;
        background: #fff7ed;
        color: #5f2d00;
        border-radius: 8px;
        padding: 12px 14px;
        font-size: 14px;
        line-height: 1.45;
        margin: 4px 0 14px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("OtoAI")

if "analysis" not in st.session_state:
    st.session_state.analysis = None

checkpoint_path = Path(st.sidebar.text_input("Model checkpoint", str(ROOT / "models" / "best_model.pt")))
uploaded_file = st.file_uploader("Otoscopic image", type=["jpg", "jpeg", "png"])

if not checkpoint_path.exists():
    st.warning(f"No trained checkpoint found at {checkpoint_path}")
    st.code("python scripts/prepare_dataset.py --input data/raw\npython scripts/train.py")

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        image_path = Path(temp_file.name)

    quality = assess_image_quality(image_path)

    preview_col, action_col = st.columns([0.42, 0.58])
    with preview_col:
        st.image(str(image_path), caption=uploaded_file.name, width=320)
        with st.expander("Image quality details", expanded=False):
            st.metric("Resolution", f"{quality.width} x {quality.height}")
            st.metric("Brightness", quality.brightness)
            st.metric("Contrast", quality.contrast)
            st.metric("Sharpness", quality.sharpness)
            for note in quality.notes:
                st.info(note)

    with action_col:
        st.subheader("Analysis")
        st.write("Run the classifier and generate the report from the uploaded image.")

        classify_clicked = checkpoint_path.exists() and st.button(
            "Classify and Generate Report",
            type="primary",
            use_container_width=True,
        )
        clear_clicked = st.button("Clear Result", use_container_width=True)

    if clear_clicked:
        st.session_state.analysis = None

    if classify_clicked:
        prediction = predict_image(checkpoint_path, image_path)
        display_name = DISPLAY_NAMES.get(prediction.predicted_class, prediction.predicted_class)
        report = reporting.build_report_markdown(str(image_path), prediction, quality=quality)

        pdf_path = ROOT / "reports" / "streamlit_prediction_report.pdf"
        pdf_ready = False
        pdf_error = None
        try:
            reporting.write_pdf_report(report, pdf_path, image_path=image_path)
            pdf_ready = True
        except Exception as exc:
            pdf_error = str(exc)

        st.session_state.analysis = {
            "image_name": uploaded_file.name,
            "prediction": prediction,
            "display_name": display_name,
            "report": report,
            "pdf_path": pdf_path,
            "pdf_ready": pdf_ready,
            "pdf_error": pdf_error,
        }

    analysis = st.session_state.analysis
    if analysis and analysis["image_name"] == uploaded_file.name:
        prediction = analysis["prediction"]

        with action_col:
            st.subheader("Prediction")
            st.markdown(
                f"""
                <div class="prediction-card">
                    <div class="prediction-label">Predicted condition</div>
                    <div class="prediction-name">{analysis["display_name"]}</div>
                    <div class="prediction-confidence">Confidence: {prediction.confidence * 100:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                <div class="caution-box">
                    <strong>Interpretation caution:</strong> This result is generated by a
                    prototype machine learning model for educational and decision-support use.
                    It is not a definitive medical diagnosis. Clinical symptoms, otoscopic
                    examination, and qualified clinician review remain necessary.
                </div>
                """,
                unsafe_allow_html=True,
            )

            if analysis["pdf_ready"]:
                st.download_button(
                    "Download PDF Report",
                    data=analysis["pdf_path"].read_bytes(),
                    file_name="otoai_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            elif analysis["pdf_error"]:
                st.caption(f"PDF export unavailable: {analysis['pdf_error']}")

        st.subheader("Report")
        st.markdown(
            f"""
            **Image:** {uploaded_file.name}  
            **Predicted condition:** {analysis["display_name"]}  
            **Confidence:** {prediction.confidence * 100:.1f}%  

            A concise PDF report has been generated with the prediction summary,
            recommended next step, and interpretation caution.
            """
        )

elif checkpoint_path.exists():
    st.info("Upload an otoscopic image to begin.")
