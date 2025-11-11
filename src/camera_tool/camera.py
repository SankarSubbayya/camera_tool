"""
Basic camera capture utilities using OpenCV.

This module provides a thin wrapper to capture single frames and video streams
with sensible defaults. It avoids heavy dependencies at import time and is
structured so that downstream tools (DeepFace, Llava) can plug in easily.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Generator, Optional, Tuple, TYPE_CHECKING
import threading
import time

if TYPE_CHECKING:  # for type checkers only, avoids runtime import
    import numpy as np  # noqa: F401

# Global lock to prevent concurrent camera access
_camera_lock = threading.Lock()
_last_release_time = 0.0


@dataclass
class CaptureConfig:
    device_index: int = 1  # Default to device 1 (Continuity Camera works better on some Macs)
    width: Optional[int] = None
    height: Optional[int] = None
    fourcc: str = "MJPG"  # Prefer a fast webcam codec where available
    api_preference: Optional[int] = None  # OpenCV backend (e.g., CAP_AVFOUNDATION)


def _ensure_cv2():
    try:
        import cv2  # type: ignore
    except Exception as exc:  # pragma: no cover - import error path
        raise RuntimeError(
            "OpenCV (cv2) is required for camera operations. Install with 'pip install opencv-python'."
        ) from exc
    return cv2


def open_capture(config: Optional[CaptureConfig] = None):
    cv2 = _ensure_cv2()
    cfg = config or CaptureConfig()
    import sys

    # Build list of API backends to try
    apis_to_try = []  # type: list[int]
    if cfg.api_preference is not None:
        apis_to_try.append(cfg.api_preference)
    if sys.platform == "darwin":
        apis_to_try.append(getattr(cv2, "CAP_AVFOUNDATION", 0))
    elif sys.platform.startswith("linux"):
        apis_to_try.append(getattr(cv2, "CAP_V4L2", 0))
    elif sys.platform.startswith("win"):
        apis_to_try.append(getattr(cv2, "CAP_DSHOW", 0))
    apis_to_try.append(getattr(cv2, "CAP_ANY", 0))

    last_err: Optional[str] = None
    cap = None
    for api in apis_to_try:
        try:
            if api:
                cap = cv2.VideoCapture(cfg.device_index, api)
            else:
                cap = cv2.VideoCapture(cfg.device_index)
            if cap is not None and cap.isOpened():
                break
        except Exception as exc:  # pragma: no cover
            last_err = str(exc)
            cap = None

    if cap is None or not cap.isOpened():
        hint = (
            "On macOS, grant camera access to your terminal/IDE (System Settings → Privacy & Security → Camera) "
            "and try --device 1 if you have multiple cameras."
        )
        raise RuntimeError(
            f"Could not open video device index {cfg.device_index}. {hint}"
            + (f" Last error: {last_err}" if last_err else "")
        )

    # Apply optional resolution settings
    if cfg.width:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.width)
    if cfg.height:
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.height)

    # Set codec when supported
    if cfg.fourcc:
        try:
            fourcc = cv2.VideoWriter_fourcc(*cfg.fourcc)
            cap.set(cv2.CAP_PROP_FOURCC, fourcc)
        except Exception:
            pass

    return cap


def capture_frame(config: Optional[CaptureConfig] = None, warmup_frames: int = 30, auto_fallback: bool = True):
    """Capture a single frame from the camera.

    Args:
        config: Camera configuration
        warmup_frames: Number of frames to skip to allow camera to adjust exposure/focus
        auto_fallback: If True, automatically try other devices if the selected one fails

    Raises:
        RuntimeError: If camera cannot be opened or is locked by another process
    """
    global _last_release_time
    cv2 = _ensure_cv2()

    cap = None
    cfg = config or CaptureConfig()

    # Acquire lock to prevent concurrent camera access
    lock_acquired = _camera_lock.acquire(timeout=10.0)

    if not lock_acquired:
        raise RuntimeError(
            "Camera is locked by another process. This usually means:\n"
            "  • Streamlit app is running in another terminal\n"
            "  • Another Python script is using the camera\n"
            "  • A previous process didn't release the camera properly\n\n"
            "Fix: Run './kill_camera_locks.sh' or 'pkill -9 -f streamlit'"
        )

    try:
        # Wait if camera was recently released (macOS needs time to fully release)
        time_since_last_release = time.time() - _last_release_time
        if time_since_last_release < 0.5:
            time.sleep(0.5 - time_since_last_release)

        # Try the specified device first
        devices_to_try = [cfg.device_index]

        # If auto_fallback enabled, also try other common devices
        if auto_fallback:
            if cfg.device_index == 0:
                devices_to_try.append(1)
            elif cfg.device_index == 1:
                devices_to_try.append(0)

        last_error = None
        for device_idx in devices_to_try:
            try:
                test_config = CaptureConfig(
                    device_index=device_idx,
                    width=cfg.width,
                    height=cfg.height,
                    fourcc=cfg.fourcc,
                    api_preference=cfg.api_preference
                )
                cap = open_capture(test_config)

                # Give camera time to initialize hardware
                time.sleep(0.5)

                # Skip initial frames to allow camera warmup and auto-exposure
                for _ in range(warmup_frames):
                    cap.read()

                # Final capture
                ok, frame = cap.read()

                if not ok:
                    cap.release()
                    cap = None
                    last_error = f"Device {device_idx}: Failed to read frame"
                    continue

                # Verify frame is not all black
                if frame.max() < 10:  # Nearly all black
                    cap.release()
                    cap = None
                    last_error = f"Device {device_idx}: Black frame (max={frame.max()})"
                    if device_idx != devices_to_try[-1]:  # Not the last device
                        print(f"⚠️  Device {device_idx} produced black frame, trying device {devices_to_try[devices_to_try.index(device_idx)+1]}...")
                    continue

                # Success!
                if device_idx != cfg.device_index:
                    print(f"✓ Automatically switched from device {cfg.device_index} to device {device_idx}")
                return frame  # BGR ndarray

            except Exception as e:
                if cap is not None:
                    cap.release()
                    cap = None
                last_error = f"Device {device_idx}: {str(e)}"
                if device_idx != devices_to_try[-1]:  # Not the last device, try next
                    continue
                raise

        # If we get here, all devices failed
        raise RuntimeError(
            f"All camera devices failed.\n"
            f"Tried devices: {devices_to_try}\n"
            f"Last error: {last_error}\n\n"
            "Solutions:\n"
            "  1. Check camera permissions (System Settings → Privacy → Camera)\n"
            "  2. Close other apps using the camera (./kill_camera_locks.sh)\n"
            "  3. Ensure iPhone Continuity Camera is connected (for Device 1)\n"
            "  4. Restart your Mac"
        )

    finally:
        # Always release the camera, even if an error occurs
        if cap is not None:
            cap.release()
            _last_release_time = time.time()
        _camera_lock.release()


def stream_frames(
    config: Optional[CaptureConfig] = None,
    *,
    max_frames: Optional[int] = None,
) -> Generator[Tuple[bool, "np.ndarray"], None, None]:
    cv2 = _ensure_cv2()
    import numpy as np  # local import to keep global import light

    cap = open_capture(config)
    try:
        count = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                yield False, np.array([])
                break
            yield True, frame
            count += 1
            if max_frames is not None and count >= max_frames:
                break
    finally:
        cap.release()


def save_image(image, path: Path | str) -> Path:
    cv2 = _ensure_cv2()
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    ok = cv2.imwrite(str(p), image)
    if not ok:
        raise RuntimeError(f"Failed to write image to {p}")
    return p


def find_working_device(max_index: int = 5, api_preference: Optional[int] = None) -> Optional[int]:
    """Probe camera device indices and return the first that opens successfully."""
    cv2 = _ensure_cv2()
    for idx in range(max_index + 1):
        try:
            if api_preference is not None:
                cap = cv2.VideoCapture(idx, api_preference)
            else:
                cap = cv2.VideoCapture(idx)
            if cap.isOpened():
                cap.release()
                return idx
        except Exception:
            pass
    return None


def probe_devices(max_index: int = 5, api_preference: Optional[int] = None) -> list[dict[str, any]]:
    """Return a list of device info dicts that can be opened.

    Tries indices from 0..max_index and returns those that open successfully
    with device name information.
    
    Returns:
        List of dicts with 'index' and 'name' keys
    """
    cv2 = _ensure_cv2()
    found: list[dict[str, any]] = []
    for idx in range(max_index + 1):
        try:
            if api_preference is not None:
                cap = cv2.VideoCapture(idx, api_preference)
            else:
                cap = cv2.VideoCapture(idx)
            if cap.isOpened():
                # Try to get device name (backend-dependent)
                name = f"Camera {idx}"
                backend = cap.getBackendName()
                if backend:
                    name = f"Camera {idx} ({backend})"
                found.append({"index": idx, "name": name})
            cap.release()
        except Exception:
            pass
    return found

