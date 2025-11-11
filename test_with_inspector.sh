#!/bin/bash
# Test the MCP server with the MCP Inspector

echo "🔍 Testing Camera Tool MCP Server with Inspector"
echo ""
echo "This will:"
echo "1. Start the MCP Inspector in your browser"
echo "2. Connect to the camera-tool MCP server"
echo "3. Let you test all 5 tools interactively"
echo ""
echo "Press Enter to continue, or Ctrl+C to cancel..."
read

cd /Users/sankar/sankar/courses/agentic-ai/camera_tool

npx @modelcontextprotocol/inspector python3 -m camera_tool.mcp_server
