# Installation Guide

Complete step-by-step installation instructions for Camera Tool.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Basic Installation](#basic-installation)
3. [Optional Dependencies](#optional-dependencies)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- **OS:** macOS (tested on Sonoma and Sequoia)
- **Python:** 3.12 or higher
- **Disk Space:** 1GB minimum
- **RAM:** 2GB minimum (4GB recommended for VQA features)

### Check Your System
```bash
# Check Python version
python3 --version

# Verify git is installed
git --version

# Check if pip is available
pip3 --version
```

### Camera Permissions
Before using the camera tool, grant camera access to your terminal:

1. Open **System Settings** on your Mac
2. Navigate to **Privacy & Security** → **Camera**
3. Find your Terminal or IDE in the list
4. Enable camera access (toggle switch on)
5. Restart your terminal/IDE for changes to take effect

**For multiple terminals:**
- Terminal.app - Enable separately
- iTerm2 - Enable separately
- VSCode Terminal - Enable for VSCode
- Cursor Terminal - Enable for Cursor

## Basic Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd camera_tool
```

### Step 2: Install Using pip

```bash
# Install in development/editable mode
pip install -e .

# Or if using uv package manager
uv pip install -e .
```

This installs the camera_tool package with core dependencies:
- opencv-python
- pillow
- streamlit
- numpy
- requests

### Step 3: Verify Installation

```bash
# Test basic import
python3 -c "from camera_tool.camera import capture_frame; print('✓ Installation successful')"
```

## Optional Dependencies

### Face Identification (DeepFace)

For face identification and recognition:

```bash
pip install -e .[deepface]
```

This adds:
- deepface
- tensorflow
- keras

**Note:** This is optional. Face detection (without identification) works without DeepFace.

### Visual Question Answering (VQA)

For caption generation and image description:

```bash
pip install -e .[vqa]
```

This adds:
- transformers
- torch
- pillow

**For best VQA performance, install Ollama** (separate from pip):

1. Download and install Ollama from https://ollama.ai
2. Pull the LLava model:
   ```bash
   ollama pull llava
   ```
3. Run Ollama in background:
   ```bash
   ollama serve
   ```

The camera tool will automatically detect Ollama and use it for faster VQA.

### All Features

To install all dependencies at once:

```bash
pip install -e .[deepface,vqa]
```

## Installation Methods

### Method 1: pip (Recommended)

```bash
pip install -e .
```

**Pros:** Simple, works everywhere
**Cons:** Uses system Python

### Method 2: uv (Package Manager)

If using uv (faster package manager):

```bash
uv pip install -e .
uv pip install -e .[deepface,vqa]
```

### Method 3: Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install package
pip install -e .
```

### Method 4: Conda

```bash
# Create conda environment
conda create -n camera_tool python=3.12
conda activate camera_tool

# Install package
pip install -e .
```

## Verification

### Test Basic Camera Capture

```bash
# Test camera access
python3 << 'EOF'
from camera_tool.camera import capture_frame, probe_devices

# List available devices
devices = probe_devices()
print("Available cameras:")
for d in devices:
    print(f"  Device {d['index']}: {d['name']}")

# Try to capture a frame
frame = capture_frame()
print(f"✓ Captured frame: {frame.shape}")
EOF
```

### Test Face Detection

```bash
python3 << 'EOF'
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces

frame = capture_frame()
faces = detect_faces(frame)
print(f"✓ Detected {len(faces)} faces")
EOF
```

### Test CLI

```bash
# Test CLI is installed
camera-tool --help

# Try to capture
camera-tool capture test.jpg
```

### Test Streamlit App

```bash
streamlit run src/camera_tool/streamlit_app.py
```

Visit `http://localhost:8501` in your browser.

## Troubleshooting

### Camera Access Issues

**Error:** "Could not open video device" or "Camera is not available"

**Solution:**
1. Check permissions: System Settings → Privacy & Security → Camera
2. Make sure to enable for your specific terminal/IDE
3. Restart terminal/IDE after enabling permissions
4. Run: `./kill_camera_locks.sh` to clear any locks

**For M1/M2 Macs specifically:**
- Use Device 1 (Continuity Camera) if available
- Fallback to Device 0 if iPhone not connected

### Permission Denied Errors

**Error:** "Permission denied" when running camera-tool

**Solution:**
```bash
# Fix file permissions
chmod +x ./kill_camera_locks.sh
chmod +x ./build_docs.sh
chmod +x ./serve_docs.sh
```

### Import Errors

**Error:** "ModuleNotFoundError: No module named 'camera_tool'"

**Solution:**
```bash
# Reinstall in editable mode
pip install -e .

# Or specify the package path
export PYTHONPATH="${PYTHONPATH}:/path/to/camera_tool/src"
```

### Camera Mutex Lock Errors

**Error:** "[mutex.cc : 452] RAW: Lock blocking"

**Solution:**
```bash
# Kill processes holding camera lock
./kill_camera_locks.sh

# Wait a moment
sleep 2

# Try again
camera-tool capture frame.jpg
```

### Black Frame Errors

**Error:** "Camera produced a black frame"

**Solution:**
```bash
# Use Device 1 instead of Device 0
camera-tool capture frame.jpg --device 1

# Or in Python:
from camera_tool.camera import capture_frame, CaptureConfig
frame = capture_frame(CaptureConfig(device_index=1))
```

### DeepFace Installation Issues

**Error:** "ModuleNotFoundError: No module named 'deepface'"

**Solution:**
```bash
# Install with deepface support
pip install -e .[deepface]

# On Apple Silicon, you might need:
pip install tensorflow-macos
```

### Ollama Not Found

**Error:** "Ollama not available" (for VQA)

**Solutions:**
1. Install Ollama from https://ollama.ai
2. Pull the LLava model: `ollama pull llava`
3. Start Ollama: `ollama serve` (in another terminal)
4. Verify it's running: `curl http://localhost:11434/api/tags`

If Ollama is not available, the system will fall back to local inference (slower).

### Streamlit Issues

**Problem:** Streamlit app doesn't start

**Solution:**
```bash
# Kill any existing streamlit processes
pkill -f streamlit

# Clear cache
rm -rf ~/.streamlit

# Try again
streamlit run src/camera_tool/streamlit_app.py
```

**Problem:** Camera doesn't work in Streamlit

**Solution:**
```bash
# Kill all processes using camera
./kill_camera_locks.sh

# Restart streamlit
streamlit run src/camera_tool/streamlit_app.py
```

### GPU/Accelerator Issues

**For Apple Silicon (M1/M2/M3):**
- MPS (Metal Performance Shaders) is automatically enabled
- No additional setup needed

**For Intel Macs:**
- CPU inference is used by default
- CUDA is supported if installed

**For VQA on Ollama:**
- Ollama handles GPU automatically
- No additional PyTorch setup needed

## Next Steps

After successful installation:

1. **Quick Start:** See [README.md](README.md#quick-start)
2. **Usage Guide:** See [USAGE.md](USAGE.md)
3. **MCP Setup:** See [MCP_SETUP.md](MCP_SETUP.md)
4. **Architecture:** See [ARCHITECTURE.md](ARCHITECTURE.md)

## Getting Help

If you encounter issues:

1. Run `./kill_camera_locks.sh` to clear locks
2. Check camera permissions in System Settings
3. Review this troubleshooting section
4. Check [README.md](README.md#troubleshooting)
5. Review module docstrings:
   ```bash
   python3 -c "from camera_tool import camera; help(camera.capture_frame)"
   ```

## Uninstallation

To remove the camera tool:

```bash
pip uninstall camera_tool
```

To completely clean up:

```bash
# Uninstall package
pip uninstall camera_tool

# Remove build artifacts
rm -rf build/ dist/ src/*.egg-info

# Remove cache
rm -rf .streamlit
```
