# Architecture Guide

Technical architecture and design decisions for Camera Tool.

## Table of Contents

1. [System Overview](#system-overview)
2. [Module Architecture](#module-architecture)
3. [Data Flow](#data-flow)
4. [Design Patterns](#design-patterns)
5. [Key Technologies](#key-technologies)
6. [Performance Considerations](#performance-considerations)

## System Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interfaces                         │
├──────────────┬──────────────┬──────────────┬────────────────┤
│   Streamlit  │     CLI      │  Python API  │   MCP Server   │
│     App      │              │              │  (Claude)      │
└──────┬───────┴──────┬───────┴──────┬───────┴────────┬───────┘
       │              │              │                │
       └──────────────┴──────────────┴────────────────┘
                      │
       ┌──────────────┴──────────────┐
       │   Core Modules              │
       ├──────────────────────────────┤
       │ • Camera Module              │
       │ • Face Module                │
       │ • VQA Module                 │
       │ • Utils                      │
       └──────────────┬───────────────┘
                      │
       ┌──────────────┴──────────────────────┐
       │  External Dependencies               │
       ├──────────────────────────────────────┤
       │ • OpenCV (camera & face detection)   │
       │ • DeepFace (face identification)     │
       │ • Transformers/LLava (VQA)          │
       │ • Ollama (quantized inference)       │
       └──────────────────────────────────────┘
```

## Module Architecture

### Camera Module (`camera.py`)

**Purpose:** Hardware abstraction layer for camera access

**Key Components:**
```python
CaptureConfig(dataclass)
├── device_index: int          # Which camera device (0, 1, ...)
├── width: int                 # Resolution width
└── height: int                # Resolution height

Functions:
├── capture_frame()            # Main entry point
├── probe_devices()            # List available cameras
└── _get_device()              # Internal device manager
```

**Design:**
- **Thread-Safe:** Uses mutex locks to prevent concurrent access
- **Auto-Fallback:** Tries multiple devices if one fails
- **Device Abstraction:** Works with built-in and Continuity cameras
- **Black Frame Detection:** Validates captured frames aren't empty

**Flow:**
```
capture_frame()
  ├─ Acquire lock (thread-safe)
  ├─ Open camera device
  ├─ Capture frames (skip first few for warmup)
  ├─ Validate frame quality
  ├─ Release device
  └─ Release lock
```

### Face Module (`face.py`)

**Purpose:** Face detection and identification

**Key Components:**
```python
FaceBBox(dataclass)
├── x, y: int                  # Bounding box position
└── w, h: int                  # Bounding box size

Functions:
├── detect_faces()             # Face detection (always available)
└── identify_faces()           # Face identification (optional)
```

**Face Detection:**
- **Method:** OpenCV Haar Cascades
- **Advantage:** Fast, always available, no dependencies
- **Disadvantage:** Less accurate than deep learning
- **Performance:** ~1-2ms per frame

**Face Identification:**
- **Method:** DeepFace (if installed)
- **Models:** VGG, ResNet, Inception
- **Advantage:** High accuracy
- **Disadvantage:** Slower, requires installation
- **Performance:** ~100-500ms per face

**Design Pattern:**
```python
# Try to identify, fall back to detection-only if not available
try:
    identities = identify_faces(frame)
except ImportError:
    # DeepFace not installed, use detection only
    faces = detect_faces(frame)
```

### VQA Module (`vqa.py`)

**Purpose:** Vision-Language Model integration for image understanding

**Architecture:**
```
describe_image(image, question)
  │
  ├─ Check Ollama availability
  │   ├─ YES: Use Ollama (quantized, fast)
  │   └─ NO: Use local transformers (slower)
  │
  ├─ Convert image (BGR → RGB)
  ├─ Prepare prompt
  └─ Return answer
```

**Dual-Mode Design:**

1. **Ollama Mode (Preferred)**
   - Requires: `ollama serve` running + LLava model
   - Speed: ~2-5 seconds per query
   - Memory: ~4GB RAM
   - Quality: llava-1.5-7b quantized (Q4_0)
   - Advantage: Fast, low memory, high quality

2. **Local Mode (Fallback)**
   - Uses: Transformers + LLava-1.5-7b
   - Speed: ~10-20 seconds per query
   - Memory: ~8GB RAM needed
   - Quantization: float16 (macOS compatible)
   - Advantage: Offline, no Ollama required

**Key Code:**
```python
_check_ollama_available()
  └─ GET http://localhost:11434/api/tags
     ├─ Returns 200: Ollama is running
     └─ Returns error: Fall back to local

_get_ollama_response(image_base64, question)
  └─ POST http://localhost:11434/api/generate
     ├─ model: "llava"
     ├─ prompt: question
     └─ images: [base64_image]

_get_processor_and_model()
  └─ Load LlavaForConditionalGeneration
     ├─ Model: llava-hf/llava-1.5-7b-hf
     ├─ Device: MPS (Apple Silicon) or CPU
     └─ Dtype: float16 (memory efficient)
```

**Global State Management:**
```python
_model_cache: Dict            # Cache loaded models
_use_ollama: Optional[bool]   # Detected on first call
```

### Streamlit App (`streamlit_app.py`)

**Purpose:** Web UI for all features

**Session State Architecture:**
```python
st.session_state
├── image_np              # Stored captured/uploaded image
├── vqa_answer            # Cached VQA response
├── vqa_question          # Which question was asked
└── vqa_generating        # Flag for generation in progress
```

**UI Flow:**
```
User selects source (Upload/Capture)
  │
  ├─ Upload: File uploader widget
  │   └─ Resets VQA state on new image
  │
  └─ Capture: "Capture" button
      └─ Calls capture_frame()
         └─ Resets VQA state on new frame
       │
       ├─ Display image
       │
       ├─ Detect faces (automatic)
       │   └─ Show bounding boxes
       │
       ├─ IF "Identify faces" checkbox
       │   └─ Show identifications
       │
       └─ IF "Run VQA" checkbox
           ├─ Display question input
           ├─ Display "Generate Caption" button
           ├─ IF button clicked
           │   ├─ Set vqa_generating = True
           │   └─ Call describe_image()
           └─ Display cached answer
```

**Session State Pattern:**
```python
# On button click, set flag
if st.button("Generate Caption"):
    st.session_state.vqa_generating = True

# On same rerun, check flag and execute
if st.session_state.vqa_generating:
    # Do expensive operation
    answer = describe_image(...)
    # Cache result
    st.session_state.vqa_answer = answer
    # Clear flag
    st.session_state.vqa_generating = False

# Display cached result
if st.session_state.vqa_answer:
    st.write(st.session_state.vqa_answer)
```

### CLI Module (`cli.py`)

**Purpose:** Command-line interface

**Command Structure:**
```
camera-tool <command> [options]
├── capture [path] [--device N]
├── count [--device N]
├── identify [--device N]
└── describe <question> [--device N]
```

**Implementation:**
- Uses argparse for argument parsing
- Wraps core module functions
- Returns exit codes for scripting
- Supports piping and redirection

### MCP Server (`mcp_server.py`)

**Purpose:** Model Context Protocol integration with Claude

**Tools Exposed:**
```
capture_image(device, save_path)
count_faces(device, return_image)
identify_faces(device, return_image)
describe_scene(question, device, return_image)
list_cameras()
```

**Protocol:**
- MCP standard format
- JSON-based communication
- Streaming responses where applicable

## Data Flow

### Capture → Detect → Identify → Describe

```
┌────────────────────┐
│   Camera Capture   │
│  (camera.py)       │
└─────────┬──────────┘
          │ BGR image (numpy array)
          │ shape: (H, W, 3)
          │ dtype: uint8
          ▼
┌────────────────────┐
│  Face Detection    │
│  (face.py)         │
└─────────┬──────────┘
          │ List[FaceBBox]
          │ [{x, y, w, h}, ...]
          │
          ├──────────────────────┐
          │                      │
          ▼                      ▼
    ┌──────────────┐     ┌──────────────┐
    │ Face ID      │     │ Display      │
    │ (optional)   │     │ Boxes        │
    └──────┬───────┘     └──────────────┘
           │ List[(BBox, Label, Conf)]
           │
           ▼
    ┌──────────────┐
    │ VQA Module   │
    │ (vqa.py)     │
    └──────┬───────┘
           │ Text answer
           │
           ▼
    ┌──────────────┐
    │ Display      │
    │ Result       │
    └──────────────┘
```

### Image Format Conversions

```
OpenCV BGR (camera.py)
  ↓ [BGR → RGB]
PIL Image (face.py)
  ↓ [PIL → numpy]
RGB numpy (vqa.py)
  ↓ [numpy → base64 OR numpy → PIL]
Ollama/Transformers
  ↓
Text response
```

**Important:** Always maintain BGR/RGB distinction:
```python
# From BGR (OpenCV) to RGB (PIL)
rgb = bgr_image[:, :, ::-1]
pil_image = Image.fromarray(rgb)

# From RGB back to BGR
bgr = rgb[:, :, ::-1]
```

## Design Patterns

### 1. Adapter Pattern
- **Camera Module:** Adapts different camera devices to uniform interface
- **Face Module:** Adapts different models (Haar vs DeepFace)
- **VQA Module:** Adapts Ollama vs Local inference

### 2. Strategy Pattern
- **VQA:** Choose between Ollama and local strategies
- **Face Detection:** Could swap Haar for YOLO/etc

### 3. Singleton Pattern
- **Model Cache:** Global `_model_cache` for loaded models
- **Prevents:** Reloading expensive models

### 4. Factory Pattern
- **Device Creation:** `_get_device()` creates device instances
- **Model Loading:** `_get_processor_and_model()` creates/retrieves models

### 5. State Machine Pattern
- **Streamlit Session State:** Controls VQA generation flow
- **States:** idle → generating → done

### 6. Template Method Pattern
- **CLI:** Base command structure, specific implementations
- **Streamlit:** Sidebar → Input → Process → Display

## Key Technologies

### OpenCV
- **Purpose:** Camera capture, face detection
- **Why:** Fast, reliable, no external dependencies
- **Algorithms:** Haar Cascades for face detection

### DeepFace
- **Purpose:** Face identification/recognition
- **Why:** Accurate, multiple model support
- **Optional:** Only needed for identification feature

### Transformers + LLava
- **Purpose:** Vision-Language Model for VQA
- **Model:** llava-1.5-7b (7 billion parameters)
- **Quantization:** float16 for memory efficiency

### Ollama
- **Purpose:** Quantized model serving
- **Quantization:** Q4_0 (4-bit) for speed
- **Size:** ~4.7GB for LLava
- **Benefits:** Fast inference, low memory

### Streamlit
- **Purpose:** Web interface
- **Why:** Rapid development, session state management
- **Features:** Widgets, caching, hot reload

### PyTorch
- **Purpose:** Deep learning inference
- **Devices:** MPS (Apple Silicon), CPU, CUDA (if available)
- **Quantization:** float16 for memory

## Performance Considerations

### Optimization Strategies

1. **Model Caching**
   - Load models once, reuse globally
   - Cache in `_model_cache` dictionary

2. **Device Selection**
   - Use Device 1 (Continuity Camera) when available
   - Automatic fallback to Device 0

3. **Quantization**
   - Use Ollama (4-bit) for speed
   - Fall back to float16 (local) if needed

4. **Image Preprocessing**
   - Resize if needed for memory constraints
   - Convert formats efficiently

5. **Threading**
   - Mutex locks prevent concurrent access
   - No parallel camera access

### Bottlenecks

| Operation | Time | Bottleneck |
|-----------|------|-----------|
| Capture | 100-200ms | Hardware |
| Face Detection | 50-100ms | OpenCV |
| Face ID | 200-500ms | DeepFace |
| VQA (Ollama) | 2-5s | Network/Model |
| VQA (Local) | 10-20s | GPU Memory |

### Memory Usage

| Component | Estimated | Notes |
|-----------|-----------|-------|
| OpenCV | ~50MB | Minimal |
| DeepFace | ~500MB | When loaded |
| Ollama Model | ~4.7GB | On disk |
| Local LLava | ~7GB | When loaded |
| Streamlit | ~200MB | Per session |

### Scaling Considerations

- **Single User:** Works well on any Mac
- **Multiple Concurrent Users:** Streamlit doesn't support (1 Python process)
- **Batch Processing:** Use CLI or Python API directly
- **Production:** Consider FastAPI + separate inference server

## Extension Points

### Adding New Face Detection Methods
```python
# In face.py
def detect_faces_yolo(image):
    # Alternative to Haar Cascades
    pass
```

### Adding New VQA Models
```python
# In vqa.py
def _get_gpt4v_response(image, question):
    # Alternative to LLava
    pass
```

### Adding New Interfaces
```python
# New module: fastapi_server.py
# Use existing core modules with REST API
```

## Testing Architecture

### Unit Test Pattern
```python
# Test core functions in isolation
def test_detect_faces():
    # Create sample image
    # Call detect_faces()
    # Assert expected output
```

### Integration Test Pattern
```python
# Test full workflows
def test_capture_to_identify():
    # Capture frame
    # Detect faces
    # Identify faces
    # Assert complete pipeline works
```

## Future Improvements

1. **Async Operations**
   - Use asyncio for non-blocking operations
   - Parallel face detection + identification

2. **Caching Layer**
   - Cache image processing results
   - Cache VQA responses for identical queries

3. **Configuration Management**
   - YAML/JSON config files
   - Environment variables for tuning

4. **Database Integration**
   - Store identified people
   - Track detection history

5. **Real-time Video Processing**
   - Continuous frame processing
   - Background worker threads

6. **Cloud Integration**
   - Upload to cloud storage
   - Use cloud inference APIs

## Dependency Graph

```
camera_tool/
├── camera.py
│   └── opencv-python
│
├── face.py
│   ├── camera.py
│   ├── opencv-python
│   ├── numpy
│   └── deepface (optional)
│
├── vqa.py
│   ├── PIL/pillow
│   ├── numpy
│   ├── requests (for Ollama)
│   └── transformers (for local)
│       └── torch
│
├── streamlit_app.py
│   ├── streamlit
│   ├── camera.py
│   ├── face.py
│   ├── vqa.py
│   ├── PIL
│   └── numpy
│
├── cli.py
│   ├── camera.py
│   ├── face.py
│   ├── vqa.py
│   └── argparse (stdlib)
│
└── mcp_server.py
    ├── camera.py
    ├── face.py
    ├── vqa.py
    └── mcp
```

## Conclusion

The architecture is designed for:
- **Modularity:** Each component is independent
- **Extensibility:** Easy to add new features
- **Performance:** Optimized for macOS
- **Usability:** Multiple interfaces for different use cases
- **Reliability:** Thread-safe, error handling, fallbacks
