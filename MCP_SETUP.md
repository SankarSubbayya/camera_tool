# Camera Tool MCP Server Setup

This document explains how to set up and use the Camera Tool as an MCP (Model Context Protocol) server with Claude Desktop or other MCP clients.

## What is MCP?

MCP (Model Context Protocol) is a standard protocol that allows AI assistants like Claude to interact with external tools and data sources. This camera tool MCP server enables Claude to:

- **Capture images** from your Mac's camera
- **Count and detect faces** in real-time
- **Identify people** using facial recognition (DeepFace)
- **Answer visual questions** about what the camera sees
- **List available cameras** on your system

## Installation

### 1. Install the Package

```bash
# Install with MCP support
pip install -e .

# Or with uv
uv pip install -e .
```

### 2. Verify MCP Dependencies

```bash
python3 -c "import mcp; print('MCP installed successfully')"
```

## Configuration

### For Claude Desktop

Add the camera-tool MCP server to your Claude Desktop configuration:

**Location:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "camera-tool": {
      "command": "python3",
      "args": [
        "-m",
        "camera_tool.mcp_server"
      ],
      "env": {
        "PYTHONPATH": "/Users/YOUR_USERNAME/path/to/camera_tool/src"
      }
    }
  }
}
```

**Important:** Replace `/Users/YOUR_USERNAME/path/to/camera_tool/src` with the actual path to your camera_tool src directory.

To get the correct path, run:
```bash
cd /Users/sankar/sankar/courses/agentic-ai/camera_tool
pwd  # Copy this output and append /src
```

### For Other MCP Clients

If using a different MCP client, use the configuration from `mcp_config.json` and adapt it to your client's format.

## Available MCP Tools

The camera tool MCP server provides 5 tools:

### 1. `capture_image`

Capture a single image from the camera.

**Parameters:**
- `device` (integer, optional): Camera device index (0 or 1). Default: 1
- `save_path` (string, optional): File path to save the captured image

**Example usage in Claude:**
```
"Please capture an image from the camera and save it to test.jpg"
```

### 2. `count_faces`

Capture an image and count the number of faces detected.

**Parameters:**
- `device` (integer, optional): Camera device index. Default: 1
- `return_image` (boolean, optional): Whether to return annotated image. Default: false

**Example usage in Claude:**
```
"How many people are in front of the camera right now?"
```

### 3. `identify_faces`

Capture an image and identify faces using DeepFace.

**Parameters:**
- `device` (integer, optional): Camera device index. Default: 1
- `return_image` (boolean, optional): Whether to return annotated image. Default: false

**Example usage in Claude:**
```
"Who is in front of the camera? Can you identify them?"
```

### 4. `describe_scene`

Capture an image and answer a question about what's visible using VQA.

**Parameters:**
- `question` (string, required): Question to ask about the scene
- `device` (integer, optional): Camera device index. Default: 1
- `return_image` (boolean, optional): Whether to return the image. Default: true

**Example usage in Claude:**
```
"What objects are visible in front of the camera?"
"Describe what you see through the camera"
"Is there a laptop on the desk?"
```

### 5. `list_cameras`

List all available camera devices on the system.

**Example usage in Claude:**
```
"What cameras are available on my Mac?"
```

## Usage Examples

Once configured, you can ask Claude to use the camera:

**Example 1: Basic capture**
```
User: "Take a picture from my camera"
Claude: [Uses capture_image tool and shows the captured image]
```

**Example 2: Face counting**
```
User: "How many people are currently in the room?"
Claude: [Uses count_faces tool] "I detected 3 faces in the current camera view."
```

**Example 3: Scene description**
```
User: "What's on my desk right now?"
Claude: [Uses describe_scene tool with question "What objects are on the desk?"]
"I can see a laptop, a coffee mug, and some papers on your desk."
```

**Example 4: Face identification**
```
User: "Who is standing in front of the camera?"
Claude: [Uses identify_faces tool] "I detected 1 person. Based on facial recognition..."
```

## Troubleshooting

### Camera Permission Issues

If you see "Could not open video device" errors:

1. Grant camera access to your terminal:
   - **System Settings** → **Privacy & Security** → **Camera**
   - Enable access for **Terminal** or **iTerm2**

2. Grant camera access to Python:
   ```bash
   # Python needs camera access
   # macOS will prompt you when first running
   ```

### Mutex Lock Errors

If you see `[mutex.cc : 452] RAW: Lock blocking`:

```bash
# Kill other processes using the camera
./kill_camera_locks.sh
```

### Black Frame Errors

The MCP server uses automatic device fallback. If Device 1 produces black frames, it will automatically try Device 0.

You can manually specify a different device:
```
"Capture an image from device 0"
```

### MCP Server Not Showing Up

1. Check Claude Desktop logs:
   ```bash
   tail -f ~/Library/Logs/Claude/mcp*.log
   ```

2. Verify the PYTHONPATH in your config matches your installation

3. Test the MCP server manually:
   ```bash
   python3 -m camera_tool.mcp_server
   # Should start without errors
   ```

4. Restart Claude Desktop after configuration changes

## Camera Device Selection

- **Device 0**: MacBook built-in camera (may produce dark frames)
- **Device 1**: iPhone Continuity Camera (recommended, requires iPhone nearby)

The MCP server defaults to Device 1 and automatically falls back to Device 0 if needed.

## Security & Privacy

- The MCP server only accesses the camera when explicitly requested by Claude
- Images are processed locally on your Mac
- No images are sent to external servers (except as part of Claude conversations)
- Face recognition data stays local (using DeepFace)

## Testing the MCP Server

Test that the MCP server works:

```bash
# 1. Start the server manually
python3 -m camera_tool.mcp_server

# 2. In another terminal, test with MCP inspector
npx @modelcontextprotocol/inspector python3 -m camera_tool.mcp_server

# 3. Or test in Claude Desktop after configuration
```

## Advanced Configuration

### Custom Device Selection

Edit the MCP server configuration to always use a specific device:

```json
{
  "mcpServers": {
    "camera-tool": {
      "command": "python3",
      "args": ["-m", "camera_tool.mcp_server"],
      "env": {
        "PYTHONPATH": "/path/to/camera_tool/src",
        "CAMERA_DEVICE": "0"
      }
    }
  }
}
```

### Environment Variables

You can set these environment variables:

- `CAMERA_DEVICE`: Default camera device index (0 or 1)
- `PYTHONPATH`: Path to camera_tool source code

## Support

For issues, see:
- Main README: [README.md](README.md)
- Troubleshooting section in README
- Run `./kill_camera_locks.sh` before reporting camera access issues

## Example Claude Conversation

```
User: "Can you see what's in front of my camera?"

Claude: I'll capture an image from your camera.
[Uses capture_image tool]
I can see a desk with a laptop, monitor, and keyboard. The image is well-lit
and captured from your Continuity Camera (Device 1).

User: "How many people are in view?"

Claude: [Uses count_faces tool]
I detected 1 face in the current camera view.

User: "What is that person doing?"

Claude: [Uses describe_scene tool with question "What is the person doing?"]
The person appears to be sitting at a desk, looking at a computer screen.
```

## Uninstallation

To remove the MCP server from Claude Desktop:

1. Edit `~/Library/Application Support/Claude/claude_desktop_config.json`
2. Remove the `camera-tool` entry from `mcpServers`
3. Restart Claude Desktop

## Next Steps

- Try asking Claude to capture images
- Experiment with face detection and identification
- Use visual question answering to describe scenes
- Integrate with other MCP tools for multi-modal workflows

Happy camera capturing with Claude! 📷
