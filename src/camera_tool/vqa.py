"""
LLava VQA integration with support for both local and Ollama models.

Provides a simple interface `describe_image(image, question)` that can use:
1. Ollama quantized models (recommended - requires `ollama serve` running)
2. Local transformers models with float16 (fallback)
"""

from __future__ import annotations

import base64
import io
import os
import warnings
from typing import Optional

import numpy as np
from PIL import Image

# Suppress TensorFlow warnings
warnings.filterwarnings("ignore", message=".*Protobuf.*")

# Global model cache to avoid reloading
_model_cache = {}
_use_ollama = None  # Will be determined on first call


def _check_ollama_available():
    """Check if Ollama server is running and accessible."""
    try:
        import requests

        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except Exception:
        return False


def _get_ollama_response(image_base64: str, question: str) -> str:
    """Query Ollama's LLava model."""
    try:
        import requests

        payload = {
            "model": "llava",
            "prompt": question,
            "images": [image_base64],
            "stream": False,
        }

        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=60,
        )

        if response.status_code == 200:
            return response.json().get("response", "").strip()
        else:
            raise RuntimeError(f"Ollama error: {response.status_code}")

    except Exception as e:
        raise RuntimeError(f"Failed to query Ollama: {e}")


def _get_processor_and_model():
    """Load LLava processor and model with float16 (CPU-friendly for macOS)."""
    if "processor" in _model_cache and "model" in _model_cache:
        return _model_cache["processor"], _model_cache["model"]

    try:
        import torch
        from transformers import AutoProcessor, LlavaForConditionalGeneration

        # Use a smaller model ID for better compatibility
        model_id = "llava-hf/llava-1.5-7b-hf"

        print("Loading LLava processor...")
        processor = AutoProcessor.from_pretrained(model_id)

        print("Loading LLava model with float16 compression...")
        # Use float16 for macOS (no CUDA/bitsandbytes needed)
        device = "mps" if torch.backends.mps.is_available() else "cpu"
        print(f"Using device: {device}")

        model = LlavaForConditionalGeneration.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            device_map=device,
        )

        _model_cache["processor"] = processor
        _model_cache["model"] = model

        return processor, model
    except Exception as e:
        raise RuntimeError(f"Failed to load LLava model: {e}")


def describe_image(image, question: Optional[str] = None) -> str:
    """
    Describe image using LLava via Ollama (preferred) or local transformers.

    Args:
        image: numpy array in BGR format (OpenCV style) or PIL Image
        question: question to ask about the image

    Returns:
        text description/answer from the model
    """
    global _use_ollama

    q = question or "What is happening in the scene?"

    try:
        # Convert BGR numpy to RGB PIL if needed
        if isinstance(image, np.ndarray):
            # Ensure proper dimensions and type
            if len(image.shape) == 3 and image.shape[2] == 3:
                # BGR to RGB
                rgb = image[:, :, ::-1]
                pil_image = Image.fromarray(rgb.astype(np.uint8))
            else:
                # Grayscale or other format
                pil_image = Image.fromarray(image.astype(np.uint8))
        else:
            pil_image = image

        # Ensure image is in RGB mode
        if pil_image.mode != "RGB":
            pil_image = pil_image.convert("RGB")

        # Check Ollama availability on first call
        if _use_ollama is None:
            _use_ollama = _check_ollama_available()
            if _use_ollama:
                print("Using Ollama LLava (quantized)...")
            else:
                print("Ollama not available, using local LLava (float16)...")

        # Use Ollama if available
        if _use_ollama:
            # Convert image to base64
            img_buffer = io.BytesIO()
            pil_image.save(img_buffer, format="PNG")
            img_base64 = base64.b64encode(img_buffer.getvalue()).decode("utf-8")

            return _get_ollama_response(img_base64, q)

        # Fallback to local transformers model
        processor, model = _get_processor_and_model()

        # Proper LLava prompt format
        prompt = f"A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the user's questions. USER: <image>\n{q} ASSISTANT:"

        # Process image first, then text (positional args matter!)
        inputs = processor(images=pil_image, text=prompt, return_tensors="pt")

        # Move inputs to the same device as the model
        for key in inputs:
            if hasattr(inputs[key], "to"):
                inputs[key] = inputs[key].to(model.device)

        # Generate response
        import torch

        with torch.no_grad():
            output_ids = model.generate(
                **inputs,
                max_new_tokens=150,
                do_sample=False,
                eos_token_id=processor.tokenizer.eos_token_id,
            )

        # Decode only the generated part (skip input tokens)
        input_token_len = inputs["input_ids"].shape[1]
        response = processor.decode(
            output_ids[0][input_token_len:],
            skip_special_tokens=True,
        )

        return response.strip()

    except Exception as e:
        return f"[VQA Error] {str(e)}"




