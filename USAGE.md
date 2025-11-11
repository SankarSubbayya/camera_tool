# Usage Guide

Comprehensive guide to using Camera Tool in different ways.

## Table of Contents

1. [Streamlit Web App](#streamlit-web-app)
2. [Command Line Interface (CLI)](#command-line-interface)
3. [Python API](#python-api)
4. [MCP Server (Claude Desktop)](#mcp-server)
5. [Code Examples](#code-examples)

## Streamlit Web App

The easiest way to interact with Camera Tool.

### Starting the App

```bash
streamlit run src/camera_tool/streamlit_app.py
```

The app will open at `http://localhost:8501` in your browser.

### Features

#### Input Section (Sidebar)
- **Image Source:** Choose between Upload or Capture from camera
- **Select Camera:** Choose which camera device to use
- **VQA Question:** Enter a question about the image
- **Run VQA:** Checkbox to enable caption/question answering
- **Identify Faces:** Checkbox to enable face identification

#### Main Interface

**Step 1: Get an Image**
- Upload a file or click "Capture from camera"
- Image appears in the main area

**Step 2: Detect Faces**
- Automatic face detection runs
- Shows count of detected faces
- Displays annotated image with bounding boxes

**Step 3: Identify Faces (Optional)**
- Enable "Identify faces (DeepFace if installed)" checkbox
- Shows identified people with confidence scores
- Displays annotated image with names/labels

**Step 4: Generate Caption (Optional)**
- Enable "Run VQA" checkbox
- Enter or modify your question
- Click "Generate Caption" button
- Wait 10-20 seconds for response
- Answer displays below with success indicator

### Workflow Example

1. Select "Upload" as image source
2. Click file uploader and choose an image
3. Image and face detection appear automatically
4. Enable "Run VQA" checkbox
5. Change question to "What colors are prominent?"
6. Click "Generate Caption"
7. Watch the spinner
8. Caption appears with green success message

## Command Line Interface

For scripting and automation.

### Basic Commands

#### Capture Image
```bash
# Capture from default camera
camera-tool capture frame.jpg

# Specify output path
camera-tool capture /path/to/output.jpg

# Use specific device
camera-tool capture frame.jpg --device 1

# Show help
camera-tool capture --help
```

#### Count Faces
```bash
# Count faces in camera view
camera-tool count

# Count from specific device
camera-tool count --device 1

# Show help
camera-tool count --help
```

#### Identify Faces
```bash
# Identify people in camera view
camera-tool identify

# Use specific device
camera-tool identify --device 1

# Show help
camera-tool identify --help
```

#### Describe Image (VQA)
```bash
# Ask a question about camera view
camera-tool describe "What is on the desk?"

# Custom question with specific device
camera-tool describe "How many laptops?" --device 1

# Show help
camera-tool describe --help
```

### CLI Workflow Example

```bash
# Step 1: Kill any camera locks
./kill_camera_locks.sh

# Step 2: Capture an image
camera-tool capture myimage.jpg

# Step 3: Count faces
camera-tool count

# Step 4: Get description
camera-tool describe "What objects are visible?"
```

## Python API

For integration into your Python code.

### Basic Usage

```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces, identify_faces
from camera_tool.vqa import describe_image

# Capture image
frame = capture_frame()

# Detect faces
faces = detect_faces(frame)
print(f"Found {len(faces)} faces")

# Identify faces (optional)
identities = identify_faces(frame)
for bbox, label, confidence in identities:
    print(f"  {label}: {confidence:.2f}")

# Ask a question (optional)
answer = describe_image(frame, "What's in the image?")
print(answer)
```

### Camera Module

```python
from camera_tool.camera import capture_frame, probe_devices, CaptureConfig

# List available cameras
devices = probe_devices()
for device in devices:
    print(f"Device {device['index']}: {device['name']}")

# Capture with default settings
frame = capture_frame()

# Capture from specific device
config = CaptureConfig(device_index=1, width=640, height=480)
frame = capture_frame(config)

# Access frame dimensions
height, width, channels = frame.shape
```

### Face Module

```python
from camera_tool.face import detect_faces, identify_faces

# Detect faces (always works)
faces = detect_faces(frame)
print(f"Detected {len(faces)} faces")

# Access face information
for face in faces:
    print(f"  Position: ({face.x}, {face.y})")
    print(f"  Size: {face.w}x{face.h}")

# Identify faces (requires DeepFace)
identities = identify_faces(frame)
for bbox, label, confidence in identities:
    print(f"  Face: {label} ({confidence:.2f})")
    print(f"  Bounding box: {bbox}")
```

### VQA Module

```python
from camera_tool.vqa import describe_image

# Basic usage
answer = describe_image(frame, "What's happening?")
print(answer)

# Default question if none provided
answer = describe_image(frame)

# Works with file paths
from PIL import Image
import numpy as np

img = Image.open("photo.jpg")
img_np = np.array(img)[:, :, ::-1]  # RGB to BGR
answer = describe_image(img_np, "Describe the scene")
```

### Complete Example

```python
#!/usr/bin/env python3
"""
Complete example using all features
"""

from camera_tool.camera import capture_frame, probe_devices
from camera_tool.face import detect_faces, identify_faces
from camera_tool.vqa import describe_image

def main():
    # List available cameras
    print("Available cameras:")
    devices = probe_devices()
    for d in devices:
        print(f"  Device {d['index']}: {d['name']}")

    # Capture image
    print("\nCapturing image...")
    frame = capture_frame()
    print(f"✓ Captured {frame.shape[1]}x{frame.shape[0]} image")

    # Detect faces
    print("\nDetecting faces...")
    faces = detect_faces(frame)
    print(f"✓ Found {len(faces)} faces")

    # Identify faces
    print("\nIdentifying faces...")
    try:
        identities = identify_faces(frame)
        for bbox, label, conf in identities:
            print(f"  - {label}: {conf:.2f}")
    except ImportError:
        print("  (DeepFace not installed)")

    # Ask a question
    print("\nGenerating caption...")
    answer = describe_image(frame, "What's happening in this image?")
    print(f"\nCaption:\n{answer}")

if __name__ == "__main__":
    main()
```

### Error Handling

```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces

try:
    frame = capture_frame()
    faces = detect_faces(frame)
    print(f"Found {len(faces)} faces")
except RuntimeError as e:
    print(f"Camera error: {e}")
    print("Try: ./kill_camera_locks.sh")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## MCP Server

For integration with Claude Desktop or other MCP clients.

### Setup

See [MCP_SETUP.md](MCP_SETUP.md) for detailed configuration.

Quick setup:
1. Edit `~/Library/Application Support/Claude/claude_desktop_config.json`
2. Add camera-tool MCP server configuration
3. Restart Claude Desktop

### Available Tools

#### capture_image
Capture a single image from camera.

```
User: "Take a picture from my camera"
Claude: [Captures image and shows it]
```

#### count_faces
Count faces in camera view.

```
User: "How many people are in front of the camera?"
Claude: [Uses count_faces] "I detected 2 faces"
```

#### identify_faces
Identify people using facial recognition.

```
User: "Who is in front of the camera?"
Claude: [Uses identify_faces] "I detected John (0.95) and Jane (0.87)"
```

#### describe_scene
Answer questions about what the camera sees.

```
User: "What's on my desk?"
Claude: [Uses describe_scene] "I can see a laptop, coffee mug, and papers"
```

#### list_cameras
List available camera devices.

```
User: "What cameras do I have?"
Claude: [Uses list_cameras] "You have Device 0 (MacBook Pro Camera) and Device 1 (Continuity Camera)"
```

## Code Examples

### Example 1: Batch Process Images

```python
from pathlib import Path
from camera_tool.face import detect_faces
from PIL import Image
import numpy as np

def process_images(directory):
    for image_path in Path(directory).glob("*.jpg"):
        img = Image.open(image_path).convert("RGB")
        img_np = np.array(img)[:, :, ::-1]
        faces = detect_faces(img_np)
        print(f"{image_path.name}: {len(faces)} faces")

process_images("./photos/")
```

### Example 2: Real-time Monitoring

```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces
import time

def monitor_faces(duration=60):
    print(f"Monitoring for {duration} seconds...")
    start = time.time()

    while time.time() - start < duration:
        frame = capture_frame()
        faces = detect_faces(frame)
        print(f"[{time.time()-start:.1f}s] Faces: {len(faces)}")
        time.sleep(2)

monitor_faces(30)
```

### Example 3: Save Annotated Images

```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces
import cv2

frame = capture_frame()
faces = detect_faces(frame)

# Draw boxes
annotated = frame.copy()
for face in faces:
    cv2.rectangle(
        annotated,
        (face.x, face.y),
        (face.x + face.w, face.y + face.h),
        (0, 255, 0),
        2
    )

# Save
cv2.imwrite("annotated.jpg", annotated)
print(f"Saved annotated image with {len(faces)} faces")
```

### Example 4: Image Analysis Pipeline

```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces, identify_faces
from camera_tool.vqa import describe_image

def analyze_scene():
    # Capture
    frame = capture_frame()

    # Detect faces
    faces = detect_faces(frame)
    print(f"Faces detected: {len(faces)}")

    # Identify if faces exist
    if faces:
        identities = identify_faces(frame)
        for bbox, label, conf in identities:
            print(f"  {label} ({conf:.2f})")

    # Describe overall scene
    description = describe_image(
        frame,
        "Provide a detailed description of this scene"
    )
    print(f"\nScene Description:\n{description}")

analyze_scene()
```

### Example 5: Camera Device Selection

```python
from camera_tool.camera import capture_frame, probe_devices, CaptureConfig

# Probe available devices
devices = probe_devices()
print("Available devices:")
for d in devices:
    print(f"  {d['index']}: {d['name']}")

# Use specific device
device_id = 1  # Continuity Camera
config = CaptureConfig(
    device_index=device_id,
    width=1280,
    height=720
)

frame = capture_frame(config)
print(f"Captured from device {device_id}: {frame.shape}")
```

## Best Practices

### Camera Access
- Always run `./kill_camera_locks.sh` before starting
- Don't run CLI and Streamlit simultaneously
- Grant proper camera permissions before using

### Face Detection
- Works without any optional dependencies
- Uses OpenCV Haar Cascades (fast and reliable)
- No special setup needed

### Face Identification
- Requires DeepFace: `pip install -e .[deepface]`
- Slower than detection
- Requires reference images for comparison

### VQA/Captions
- For speed: Install and run Ollama
- For offline: Use local inference (slower)
- Works with both JPEG and PNG images

### Performance
- Use Device 1 (Continuity Camera) when available
- Cache results when possible
- Consider resolution for slower devices

## Troubleshooting

### "Camera is locked"
```bash
./kill_camera_locks.sh
```

### "ModuleNotFoundError"
```bash
# Reinstall with specific features
pip install -e .[deepface,vqa]
```

### "Black frames"
```bash
# Use Device 1 instead of Device 0
camera-tool capture frame.jpg --device 1
```

### VQA takes too long
```bash
# Install and run Ollama for faster results
# Visit https://ollama.ai to install
ollama serve
```

## Next Steps

- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- See [MCP_SETUP.md](MCP_SETUP.md) for Claude integration
- Review [README.md](README.md) for overview
