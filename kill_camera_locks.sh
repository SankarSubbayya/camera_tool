#!/bin/bash
#-------------------------------------------------------------------------------------------
#  Camera Lock Cleanup Script
#
#  This script kills any processes that might be holding camera locks.
#  Run this if you encounter "RAW: Lock blocking" mutex errors.
#
#  Usage: ./kill_camera_locks.sh
#-------------------------------------------------------------------------------------------

echo "🔍 Searching for processes using the camera..."
echo ""

# Find all streamlit processes
STREAMLIT_PIDS=$(ps aux | grep "streamlit run" | grep -v grep | awk '{print $2}')

if [ -n "$STREAMLIT_PIDS" ]; then
    echo "📱 Found streamlit processes:"
    ps aux | grep "streamlit run" | grep -v grep | awk '{print "   PID", $2, "-", $11, $12, $13, $14}'
    echo ""
    echo "🔪 Killing streamlit processes..."
    echo "$STREAMLIT_PIDS" | xargs kill -9 2>/dev/null
    sleep 1
    echo "✓ Streamlit processes killed"
else
    echo "✓ No streamlit processes found"
fi

echo ""

# Find any hanging camera-tool processes
CAMERA_PIDS=$(ps aux | grep "camera-tool" | grep -v grep | grep -v "kill_camera" | awk '{print $2}')

if [ -n "$CAMERA_PIDS" ]; then
    echo "📷 Found camera-tool processes:"
    ps aux | grep "camera-tool" | grep -v grep | grep -v "kill_camera" | awk '{print "   PID", $2}'
    echo ""
    echo "🔪 Killing camera-tool processes..."
    echo "$CAMERA_PIDS" | xargs kill -9 2>/dev/null
    sleep 1
    echo "✓ Camera-tool processes killed"
else
    echo "✓ No camera-tool processes found"
fi

echo ""

# Find any Python processes using camera module
PYTHON_CAMERA_PIDS=$(ps aux | grep -i "python.*camera" | grep -v grep | grep -v "kill_camera" | awk '{print $2}')

if [ -n "$PYTHON_CAMERA_PIDS" ]; then
    echo "🐍 Found Python camera processes:"
    ps aux | grep -i "python.*camera" | grep -v grep | grep -v "kill_camera" | awk '{print "   PID", $2}'
    echo ""
    echo "🔪 Killing Python camera processes..."
    echo "$PYTHON_CAMERA_PIDS" | xargs kill -9 2>/dev/null
    sleep 1
    echo "✓ Python camera processes killed"
else
    echo "✓ No Python camera processes found"
fi

echo ""
echo "========================================="
echo "✅ Camera lock cleanup complete!"
echo "========================================="
echo ""
echo "The camera should now be available."
echo "Try your camera command again."
