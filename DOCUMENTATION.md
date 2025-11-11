# Camera Tool Documentation Index

Complete documentation for the Camera Tool project.

## Quick Navigation

### Getting Started
- **[README.md](README.md)** - Project overview and quick start (5 min read)
- **[INSTALLATION.md](INSTALLATION.md)** - Detailed installation instructions (10 min read)

### Using the Tool
- **[USAGE.md](USAGE.md)** - Comprehensive usage guide with examples (20 min read)
  - Streamlit web app
  - Command-line interface
  - Python API
  - MCP Server (Claude Desktop)
  - Code examples

### Technical Details
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design patterns (15 min read)
  - Module structure
  - Data flow diagrams
  - Design patterns
  - Performance considerations
  - Extension points

### Integration with Claude
- **[MCP_SETUP.md](MCP_SETUP.md)** - MCP server setup for Claude Desktop (10 min read)
- **[QUICKSTART_MCP.md](QUICKSTART_MCP.md)** - Quick MCP integration guide (5 min read)

## Documentation by Use Case

### I want to...

#### Install and run the tool
1. Start: [INSTALLATION.md](INSTALLATION.md)
2. Then: [USAGE.md](USAGE.md) - Streamlit section

#### Use it from the command line
1. Start: [INSTALLATION.md](INSTALLATION.md) - Installation section
2. Then: [USAGE.md](USAGE.md) - CLI section
3. Examples: [USAGE.md](USAGE.md) - Code Examples section

#### Use it in my Python code
1. Start: [INSTALLATION.md](INSTALLATION.md) - Installation section
2. Then: [USAGE.md](USAGE.md) - Python API section
3. Examples: [USAGE.md](USAGE.md) - Code Examples section

#### Integrate with Claude Desktop
1. Start: [QUICKSTART_MCP.md](QUICKSTART_MCP.md)
2. Details: [MCP_SETUP.md](MCP_SETUP.md)

#### Understand the architecture
1. Start: [ARCHITECTURE.md](ARCHITECTURE.md)
2. Data flow: [ARCHITECTURE.md](ARCHITECTURE.md) - Data Flow section
3. Module details: [ARCHITECTURE.md](ARCHITECTURE.md) - Module Architecture section

#### Fix a problem
1. First: [README.md](README.md) - Troubleshooting section
2. Detailed: [INSTALLATION.md](INSTALLATION.md) - Troubleshooting section
3. Technical: [ARCHITECTURE.md](ARCHITECTURE.md) - Performance section

#### Extend or modify the code
1. Start: [ARCHITECTURE.md](ARCHITECTURE.md) - Module Architecture section
2. Design: [ARCHITECTURE.md](ARCHITECTURE.md) - Design Patterns section
3. Extensions: [ARCHITECTURE.md](ARCHITECTURE.md) - Extension Points section

## Features Overview

### Camera Capture
- 📷 Built-in and Continuity Camera support
- 🔄 Automatic device fallback
- 🧵 Thread-safe access with mutex locks
- See: [USAGE.md](USAGE.md) - Camera Module, [ARCHITECTURE.md](ARCHITECTURE.md) - Camera Module

### Face Detection
- 👤 Fast detection with OpenCV Haar Cascades
- ✅ Always available (no dependencies)
- 📊 Real-time performance
- See: [USAGE.md](USAGE.md) - Face Module, [ARCHITECTURE.md](ARCHITECTURE.md) - Face Module

### Face Identification (Optional)
- 🔍 DeepFace-based recognition
- 🎯 High accuracy
- 📝 Confidence scores
- See: [INSTALLATION.md](INSTALLATION.md) - DeepFace support, [USAGE.md](USAGE.md) - Face Module

### Visual Q&A (Optional)
- 💬 LLava vision-language model
- ⚡ Ollama quantized (4-bit) for speed
- 💾 Local float16 fallback
- 🤖 Answer questions about images
- See: [INSTALLATION.md](INSTALLATION.md) - VQA setup, [USAGE.md](USAGE.md) - VQA Module

### Multiple Interfaces
- 🖥️ **Streamlit App** - Interactive web interface
  - See: [USAGE.md](USAGE.md) - Streamlit Web App
- 🖨️ **CLI** - Command-line interface
  - See: [USAGE.md](USAGE.md) - Command Line Interface
- 🐍 **Python API** - Direct library usage
  - See: [USAGE.md](USAGE.md) - Python API
- 🤖 **MCP Server** - Claude Desktop integration
  - See: [MCP_SETUP.md](MCP_SETUP.md), [QUICKSTART_MCP.md](QUICKSTART_MCP.md)

## Key Files

### Documentation Files
- `README.md` - Main project documentation
- `INSTALLATION.md` - Installation instructions
- `USAGE.md` - How to use the tool
- `ARCHITECTURE.md` - Technical architecture
- `MCP_SETUP.md` - MCP server setup
- `QUICKSTART_MCP.md` - Quick MCP guide
- `DOCUMENTATION.md` - This file

### Source Code
- `src/camera_tool/camera.py` - Camera capture and device management
- `src/camera_tool/face.py` - Face detection and identification
- `src/camera_tool/vqa.py` - Visual question answering
- `src/camera_tool/streamlit_app.py` - Web interface
- `src/camera_tool/cli.py` - Command-line interface
- `src/camera_tool/mcp_server.py` - MCP server for Claude
- `src/camera_tool/__init__.py` - Package initialization

### Configuration
- `pyproject.toml` - Project configuration and dependencies
- `.gitignore` - Git ignore rules
- `config.yaml` - Application configuration

### Utilities
- `kill_camera_locks.sh` - Clear camera lock issues

## Troubleshooting Quick Links

| Issue | Solution |
|-------|----------|
| Camera lock error | [INSTALLATION.md](INSTALLATION.md#camera-mutex-lock-errors) |
| Camera permission denied | [INSTALLATION.md](INSTALLATION.md#permission-denied-errors) |
| Black frames | [INSTALLATION.md](INSTALLATION.md#black-frame-errors) |
| DeepFace errors | [INSTALLATION.md](INSTALLATION.md#deepface-installation-issues) |
| VQA not working | [INSTALLATION.md](INSTALLATION.md#ollama-not-found) |
| Streamlit issues | [INSTALLATION.md](INSTALLATION.md#streamlit-issues) |

## Documentation Statistics

- **Total Documentation:** ~55 KB
- **Total Pages:** 6 markdown files
- **Code Examples:** 20+ examples
- **Diagrams:** 3+ ASCII diagrams
- **Tables:** 5+ reference tables

## Documentation Structure

```
Documentation/
├── README.md                    # Overview & quick start
├── INSTALLATION.md              # Installation & troubleshooting
├── USAGE.md                     # How to use (all interfaces)
├── ARCHITECTURE.md              # Technical design details
├── MCP_SETUP.md                 # MCP configuration
├── QUICKSTART_MCP.md            # Quick MCP guide
└── DOCUMENTATION.md             # This index file
```

## Reading Recommendations

### For First-Time Users
1. [README.md](README.md) - 5 minutes
2. [INSTALLATION.md](INSTALLATION.md) - 10 minutes
3. [USAGE.md](USAGE.md) - Streamlit section - 5 minutes
4. **Start using!**

### For Power Users
1. [USAGE.md](USAGE.md) - All sections - 20 minutes
2. [ARCHITECTURE.md](ARCHITECTURE.md) - 15 minutes
3. Code examples in [USAGE.md](USAGE.md) - Code Examples
4. **Start coding!**

### For Integration with Claude
1. [QUICKSTART_MCP.md](QUICKSTART_MCP.md) - 5 minutes
2. [MCP_SETUP.md](MCP_SETUP.md) - 10 minutes
3. Start using with Claude!

### For Developers
1. [ARCHITECTURE.md](ARCHITECTURE.md) - Full read - 15 minutes
2. Source code in `src/camera_tool/` - review modules
3. [USAGE.md](USAGE.md) - Code Examples - 10 minutes
4. Start extending!

## Version Information

- **Project Version:** 1.0.0
- **Python:** 3.12+
- **macOS:** Sonoma/Sequoia
- **Last Updated:** 2025-11-03

## Support & Contribution

For issues:
1. Check [INSTALLATION.md](INSTALLATION.md) - Troubleshooting section
2. Review [README.md](README.md) - Troubleshooting section
3. Run `./kill_camera_locks.sh` before reporting camera issues

## License

[Your License Here]

---

**Start here:** [README.md](README.md) → [INSTALLATION.md](INSTALLATION.md) → [USAGE.md](USAGE.md)
