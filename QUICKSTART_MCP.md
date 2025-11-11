# Camera Tool MCP - Quick Start Guide

## What You Have

A working MCP server that lets Claude Desktop access your Mac's camera! 🎉

## Test It Right Now (No Claude Desktop Needed)

```bash
cd /Users/sankar/sankar/courses/agentic-ai/camera_tool

# Test the MCP tools
python3 test_mcp_tools.py
```

This will:
- ✅ List available cameras
- ✅ Capture an image
- ✅ Count faces
- ✅ Save image to `mcp_tool_test.jpg`

## Use with Claude Desktop (Full Experience)

### Step 1: Find Your Config File

```bash
# Open Claude Desktop config
open ~/Library/Application\ Support/Claude/
```

Look for `claude_desktop_config.json`. If it doesn't exist, create it.

### Step 2: Add Camera Tool Configuration

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "camera-tool": {
      "command": "python3",
      "args": ["-m", "camera_tool.mcp_server"],
      "env": {
        "PYTHONPATH": "/Users/sankar/sankar/courses/agentic-ai/camera_tool/src"
      }
    }
  }
}
```

**Important:** If you already have other MCP servers configured, just add the `"camera-tool"` entry inside the existing `"mcpServers"` object.

### Step 3: Restart Claude Desktop

Quit and reopen Claude Desktop completely.

### Step 4: Test with Claude

Open a new conversation in Claude Desktop and try:

```
"Take a picture from my camera"
```

```
"How many people are in front of the camera?"
```

```
"What objects do you see on my desk?"
```

```
"Capture an image and save it to photo.jpg"
```

## Troubleshooting

### Camera Permission Error

If you see "Could not open video device":

1. Grant camera access to Terminal:
   - **System Settings** → **Privacy & Security** → **Camera**
   - Enable **Terminal** or **iTerm2**

2. Restart your terminal

### Mutex Lock Error

If you see `[mutex.cc : 452] RAW: Lock blocking`:

```bash
# Kill processes holding camera
./kill_camera_locks.sh
```

### MCP Server Not Showing in Claude

1. Check the config file path is correct
2. Verify PYTHONPATH in config matches your installation
3. Check Claude Desktop logs:
   ```bash
   tail -f ~/Library/Logs/Claude/mcp*.log
   ```
4. Restart Claude Desktop

### Test the Server Manually

```bash
# Quick test
python3 test_mcp_tools.py

# Full interactive test with MCP Inspector
./test_with_inspector.sh
```

## What Can You Do?

### 1. Basic Camera Capture
```
Claude: "Take a picture"
Claude: "Capture an image and save it to desk.jpg"
Claude: "Show me what the camera sees"
```

### 2. Face Detection
```
Claude: "How many people are in the room?"
Claude: "Count the faces in front of the camera"
Claude: "Are there any people visible?"
```

### 3. Face Identification
```
Claude: "Who is in front of the camera?"
Claude: "Identify the person in view"
```

### 4. Visual Question Answering
```
Claude: "What objects are on my desk?"
Claude: "Describe what you see through the camera"
Claude: "Is there a laptop visible?"
Claude: "What color is the wall behind me?"
```

### 5. Camera Management
```
Claude: "What cameras are available?"
Claude: "List all camera devices"
```

## Available Tools

The MCP server provides 5 tools:

1. **capture_image** - Capture and return an image
2. **count_faces** - Count faces in camera view
3. **identify_faces** - Identify people (requires DeepFace)
4. **describe_scene** - Answer questions about camera view
5. **list_cameras** - List available camera devices

## Camera Devices

- **Device 0**: MacBook built-in camera (may be dark)
- **Device 1**: iPhone Continuity Camera (recommended)

The server automatically tries Device 1 first, then falls back to Device 0 if needed.

## Files You Can Run

All in `/Users/sankar/sankar/courses/agentic-ai/camera_tool/`:

```bash
# Test MCP tools directly
python3 test_mcp_tools.py

# Test with MCP Inspector (browser-based)
./test_with_inspector.sh

# Run MCP server manually
python3 test_mcp.py

# Clean camera locks
./kill_camera_locks.sh

# CLI commands (without MCP)
python3 -m camera_tool.cli capture test.jpg
python3 -m camera_tool.cli count
```

## Example Claude Conversation

```
You: "Can you see what's on my desk?"

Claude: I'll capture an image from your camera.
[Uses capture_image tool]
I can see a laptop, a coffee mug, a notebook, and a pen on your desk.
The laptop screen shows some code.

You: "How many monitors do I have?"

Claude: [Uses describe_scene tool]
Based on the camera view, I can see 2 monitors - one laptop screen
and one external monitor to the right.

You: "Are there any people in the room?"

Claude: [Uses count_faces tool]
I detected 1 person in the current camera view.
```

## Next Steps

1. ✅ Test tools: `python3 test_mcp_tools.py`
2. ✅ Configure Claude Desktop (see Step 2 above)
3. ✅ Restart Claude Desktop
4. ✅ Ask Claude to take a picture
5. ✅ Explore visual Q&A capabilities

## Documentation

- **Full Setup Guide**: [MCP_SETUP.md](MCP_SETUP.md)
- **Main README**: [README.md](README.md)
- **Troubleshooting**: See README.md

## Support

Having issues? Try:
1. `./kill_camera_locks.sh` - Clean camera locks
2. `python3 test_mcp_tools.py` - Test tools work
3. Check camera permissions in System Settings
4. See [MCP_SETUP.md](MCP_SETUP.md) troubleshooting section

---

**You're all set! The MCP server is ready to use. 📷✨**
