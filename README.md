# 📷 Camera Tool

A comprehensive Python toolkit for camera capture, face detection, face identification, and visual question answering (VQA). Supports multiple interfaces including CLI, Python API, Streamlit web app, and MCP server integration with Claude.

## Features

- 📷 **Camera Capture** - Capture images from built-in or Continuity Camera with automatic fallback
- 👤 **Face Detection** - Detect and count faces using OpenCV Haar Cascades
- 🔍 **Face Identification** - Identify people using DeepFace (optional)
- 💬 **Visual Q&A** - Ask questions about images using LLava via Ollama or local inference
- 🤖 **MCP Integration** - Use with Claude Desktop or other MCP clients
- 🖥️ **Web Interface** - Interactive Streamlit app for easy access
- 🔄 **Auto Fallback** - Automatically switches between camera devices
- 🔒 **Thread-Safe** - Mutex locks prevent concurrent camera access issues
- 📱 **Multi-Interface** - CLI, Python API, Streamlit app, and MCP server

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd camera_tool

# Install the package
pip install -e .

# Optional: Install face identification support
pip install -e .[deepface]

# Optional: Install VQA support
pip install -e .[vqa]
```

### Usage

**Run the Streamlit app:**
```bash
streamlit run src/camera_tool/streamlit_app.py
```

**Use the CLI:**
```bash
camera-tool capture frame.jpg
camera-tool count
camera-tool identify
camera-tool describe "What do you see?"
```

**Python API:**
```python
from camera_tool.camera import capture_frame
from camera_tool.face import detect_faces, identify_faces
from camera_tool.vqa import describe_image

frame = capture_frame()
faces = detect_faces(frame)
print(f"Found {len(faces)} faces")

# Optional: Identify faces
identities = identify_faces(frame)
print(identities)

# Optional: Ask a question about the image
answer = describe_image(frame, "What is happening?")
print(answer)
```

**MCP Server (Claude Desktop):**
```json
{
  "mcpServers": {
    "camera-tool": {
      "command": "python3",
      "args": ["-m", "camera_tool.mcp_server"]
    }
  }
}
```

## Documentation

- **[INSTALLATION.md](INSTALLATION.md)** - Detailed setup instructions
- **[USAGE.md](USAGE.md)** - Feature guides and examples
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical architecture and design
- **[MCP_SETUP.md](MCP_SETUP.md)** - MCP server configuration for Claude Desktop
- **[QUICKSTART_MCP.md](QUICKSTART_MCP.md)** - Quick MCP setup guide

## Project Structure

```
camera_tool/
├── src/camera_tool/
│   ├── __init__.py           # Package initialization
│   ├── camera.py             # Camera capture and device management
│   ├── face.py               # Face detection and identification
│   ├── vqa.py                # Visual question answering (VQA)
│   ├── streamlit_app.py      # Streamlit web interface
│   ├── mcp_server.py         # MCP server for Claude Desktop
│   ├── cli.py                # Command-line interface
│   └── launch.py             # App launcher
├── docs/                     # Documentation
├── tests/                    # Test files
├── pyproject.toml            # Project configuration
└── README.md                 # This file
```

## Core Modules

### Camera Module (`camera.py`)
- `capture_frame()` - Capture a single frame from camera
- `probe_devices()` - List available camera devices
- `CaptureConfig` - Configuration class for camera capture

### Face Module (`face.py`)
- `detect_faces()` - Detect faces in an image using OpenCV
- `identify_faces()` - Identify people using DeepFace
- `FaceBBox` - Face bounding box data class

### VQA Module (`vqa.py`)
- `describe_image()` - Answer questions about images using LLava
- Supports both Ollama (quantized) and local float16 inference

### Streamlit App
- Interactive web interface at `http://localhost:8501`
- Real-time camera capture and image upload
- Face detection with visual annotations
- Caption generation with persistent caching

### CLI (`cli.py`)
Commands:
- `camera-tool capture` - Capture image
- `camera-tool count` - Count faces
- `camera-tool identify` - Identify faces
- `camera-tool describe` - Ask questions about images

## Requirements

- **Python:** 3.12+
- **OS:** macOS (tested on Sonoma/Sequoia)
- **Dependencies:** Listed in `pyproject.toml`

### Optional Requirements
- **Face ID:** DeepFace (install with `pip install -e .[deepface]`)
- **VQA:** Ollama with LLava model or transformers library

## System Requirements

### Camera Access
- Grant camera permissions to your terminal/IDE:
  1. System Settings → Privacy & Security → Camera
  2. Enable access for Terminal, iTerm2, or your IDE
  3. Restart terminal after granting permissions

### GPU/Acceleration (Optional)
- **Apple Silicon Macs:** Uses Metal Performance Shaders (MPS) for acceleration
- **Intel Macs:** Uses CPU or CUDA if available
- **VQA with Ollama:** Requires ~5GB RAM (quantized models)

## Troubleshooting

### Camera Lock Issues
```bash
# Kill processes holding camera lock
./kill_camera_locks.sh
```

### Camera Permissions
1. System Settings → Privacy & Security → Camera
2. Enable for your terminal/IDE
3. Restart terminal

### Black Frames
- Use Device 1 (Continuity Camera) instead of Device 0
- Manual selection: `camera-tool capture frame.jpg --device 1`

### VQA Not Working
- **For Ollama:** Run `ollama serve` in another terminal
- **For local inference:** Ensure transformers library is installed

See [INSTALLATION.md](INSTALLATION.md) for detailed troubleshooting.

## Development

### Running Tests
```bash
pytest
```

### Code Structure
- Each module is self-contained with minimal dependencies
- Thread-safe camera operations using mutex locks
- Session-based state management in Streamlit
- Environment-aware model loading (Ollama vs. local)

### Contributing
1. Install development dependencies
2. Run tests before submitting changes
3. Follow existing code style and patterns

## License

[Your License Here]

## Support

For issues and questions:
1. Check the [Troubleshooting section](INSTALLATION.md#troubleshooting)
2. Review documentation files
3. Run `./kill_camera_locks.sh` before reporting camera issues

## Changelog

### Version 1.0.0
- Initial release with camera capture, face detection, identification, and VQA
- Streamlit web interface
- MCP server for Claude Desktop integration
- CLI and Python API interfaces
