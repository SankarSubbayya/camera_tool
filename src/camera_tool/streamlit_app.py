from __future__ import annotations

import io
from pathlib import Path

import streamlit as st
from PIL import Image
import numpy as np

from camera_tool.camera import capture_frame, probe_devices, CaptureConfig
from camera_tool.face import detect_faces, FaceBBox
from camera_tool.vqa import describe_image


def _to_pil(image_bgr) -> Image.Image:
    # Convert BGR (OpenCV) to RGB for display
    rgb = image_bgr[:, :, ::-1]
    return Image.fromarray(rgb)


def _draw_boxes(image_bgr, boxes: list[FaceBBox], color=(0, 255, 0)):
    import cv2

    annotated = image_bgr.copy()
    for b in boxes:
        cv2.rectangle(annotated, (b.x, b.y), (b.x + b.w, b.y + b.h), color, 2)
    return annotated


@st.cache_data(ttl=300)  # Cache for 5 minutes to avoid probing on every rerun
def _probe_devices_cached():
    """Probe available camera devices, cached to prevent repeated camera access."""
    return probe_devices(max_index=5)




def main():
    st.set_page_config(page_title="camera_tool", page_icon="📷", layout="centered")
    st.title("📷 camera_tool")
    st.caption("Observe – Reason – Act with camera input")

    # Initialize session state for storing results
    if "image_np" not in st.session_state:
        st.session_state.image_np = None
    if "vqa_answer" not in st.session_state:
        st.session_state.vqa_answer = None
    if "vqa_question" not in st.session_state:
        st.session_state.vqa_question = None
    if "vqa_generating" not in st.session_state:
        st.session_state.vqa_generating = False

    with st.sidebar:
        st.header("Input")
        source = st.radio("Image source", ["Upload", "Capture"], index=0, horizontal=True)
        available = _probe_devices_cached()
        device_options = [d["index"] for d in available] if available else [1]
        device_labels = [d["name"] for d in available] if available else ["Camera 1"]
        device = st.selectbox(
            "Select Camera",
            options=device_options,
            format_func=lambda x: device_labels[device_options.index(x)] if x in device_options else f"Camera {x}",
            index=0 if len(device_options) > 0 else 0,
            help="Select camera device (Device 1 is default - Continuity Camera)",
        )
        question = st.text_input("VQA question", "What is happening in the scene?")
        run_vqa = st.checkbox("Run VQA", value=False)

    if source == "Upload":
        f = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
        if f is not None:
            img = Image.open(f).convert("RGB")
            st.session_state.image_np = np.array(img)[:, :, ::-1]  # RGB -> BGR for our pipeline
            st.session_state.vqa_answer = None  # Reset VQA answer on new image
            st.session_state.vqa_question = None
            st.session_state.vqa_generating = False
    else:
        if st.button("Capture from camera"):
            with st.spinner("Capturing from camera..."):
                try:
                    import time
                    frame = capture_frame(CaptureConfig(device_index=int(device)))
                    st.session_state.image_np = frame
                    st.session_state.vqa_answer = None  # Reset VQA answer on new image
                    st.session_state.vqa_question = None
                    st.session_state.vqa_generating = False
                    # Small delay to ensure camera is fully released before next rerun
                    time.sleep(0.3)
                    st.success("Frame captured successfully!")
                except Exception as e:
                    st.error(f"Camera error: {e}")
                    st.info("Try closing other apps using the camera or use a different device index.")

    image_np = st.session_state.image_np
    if image_np is None:
        st.info("Upload an image or capture from camera to begin.")
        return

    st.subheader("Input image")
    st.image(_to_pil(image_np), use_container_width=True)

    faces = detect_faces(image_np)
    st.write(f"Detected faces: {len(faces)}")

    annotated = _draw_boxes(image_np, faces)
    st.image(_to_pil(annotated), caption="Detections", use_container_width=True)

    if run_vqa:
        st.subheader("VQA - Visual Question Answering")
        st.write(f"**Question:** {question}")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            generate_button = st.button("🎬 Generate Caption", type="primary", use_container_width=True)

        # When button is clicked, generate caption immediately
        if generate_button:
            st.info("🔄 Generating caption with Ollama LLava... Please wait 10-20 seconds...")
            try:
                import time
                start = time.time()
                answer = describe_image(image_np, question)
                elapsed = time.time() - start
                
                st.session_state.vqa_answer = answer
                st.session_state.vqa_question = question
                st.session_state.vqa_time = elapsed
                
                st.success(f"✓ Caption generated in {elapsed:.1f} seconds!")
                st.write("**Answer:**")
                st.write(answer)
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)
                st.info("Make sure Ollama is running: `ollama serve`")
                st.code(str(e))

        # Display the cached answer if available and question hasn't changed
        elif st.session_state.vqa_answer and st.session_state.vqa_question == question:
            st.divider()
            if st.session_state.vqa_answer.startswith("Error"):
                st.error(st.session_state.vqa_answer)
                st.info("Make sure Ollama is running: `ollama serve`")
            else:
                elapsed = st.session_state.get("vqa_time", 0)
                st.success(f"✓ Caption generated in {elapsed:.1f} seconds!")
                st.write("**Answer:**")
                st.write(st.session_state.vqa_answer)


if __name__ == "__main__":
    main()


