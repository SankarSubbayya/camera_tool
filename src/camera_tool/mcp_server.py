"""
MCP (Model Context Protocol) Server for Camera Tool.

This module provides an MCP server that exposes camera capture functionality
to AI assistants like Claude. It allows capturing images, detecting faces,
identifying people, and answering visual questions about camera feeds.
"""

from __future__ import annotations

import asyncio
import base64
import io
import logging
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource

from camera_tool.camera import capture_frame, probe_devices, CaptureConfig, save_image
from camera_tool.face import detect_faces, identify_faces
from camera_tool.vqa import describe_image

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("camera-mcp-server")

# Create MCP server
app = Server("camera-tool")


def image_to_base64(image_array) -> str:
    """Convert numpy image array to base64 encoded JPEG string."""
    import cv2
    from PIL import Image

    # Convert BGR to RGB
    rgb_image = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(rgb_image)

    # Save to bytes buffer
    buffer = io.BytesIO()
    pil_image.save(buffer, format="JPEG", quality=95)
    buffer.seek(0)

    # Encode to base64
    return base64.b64encode(buffer.read()).decode('utf-8')


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available camera tools."""
    return [
        Tool(
            name="capture_image",
            description=(
                "Capture a single image from the camera. "
                "Returns the captured image as base64-encoded JPEG. "
                "Optional: specify device index (0=built-in, 1=Continuity Camera). "
                "Optional: specify save_path to save image to file."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "device": {
                        "type": "integer",
                        "description": "Camera device index (0 or 1). Default: 1 (Continuity Camera)",
                        "default": 1,
                    },
                    "save_path": {
                        "type": "string",
                        "description": "Optional file path to save the captured image",
                    },
                },
            },
        ),
        Tool(
            name="count_faces",
            description=(
                "Capture an image and count the number of faces detected. "
                "Returns the count and optionally the annotated image."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "device": {
                        "type": "integer",
                        "description": "Camera device index",
                        "default": 1,
                    },
                    "return_image": {
                        "type": "boolean",
                        "description": "Whether to return the annotated image with face boxes",
                        "default": False,
                    },
                },
            },
        ),
        Tool(
            name="identify_faces",
            description=(
                "Capture an image and identify faces using DeepFace (if installed). "
                "Returns face detection results with identity labels and confidence scores."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "device": {
                        "type": "integer",
                        "description": "Camera device index",
                        "default": 1,
                    },
                    "return_image": {
                        "type": "boolean",
                        "description": "Whether to return the annotated image",
                        "default": False,
                    },
                },
            },
        ),
        Tool(
            name="describe_scene",
            description=(
                "Capture an image and answer a question about what's visible. "
                "Uses vision-language model (VQA) to describe the scene. "
                "Example questions: 'What objects are visible?', 'How many people?', "
                "'What is the person doing?'"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "Question to ask about the scene",
                        "default": "What is happening in this scene?",
                    },
                    "device": {
                        "type": "integer",
                        "description": "Camera device index",
                        "default": 1,
                    },
                    "return_image": {
                        "type": "boolean",
                        "description": "Whether to return the captured image",
                        "default": True,
                    },
                },
                "required": ["question"],
            },
        ),
        Tool(
            name="list_cameras",
            description="List all available camera devices on the system.",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent | ImageContent]:
    """Handle tool calls from the MCP client."""
    try:
        if name == "capture_image":
            return await handle_capture_image(arguments)
        elif name == "count_faces":
            return await handle_count_faces(arguments)
        elif name == "identify_faces":
            return await handle_identify_faces(arguments)
        elif name == "describe_scene":
            return await handle_describe_scene(arguments)
        elif name == "list_cameras":
            return await handle_list_cameras(arguments)
        else:
            raise ValueError(f"Unknown tool: {name}")
    except Exception as e:
        logger.error(f"Error in tool {name}: {e}", exc_info=True)
        return [TextContent(type="text", text=f"Error: {str(e)}")]


async def handle_capture_image(args: dict) -> list[TextContent | ImageContent]:
    """Handle capture_image tool call."""
    device = args.get("device", 1)
    save_path = args.get("save_path")

    logger.info(f"Capturing image from device {device}")

    # Capture frame
    config = CaptureConfig(device_index=device)
    frame = capture_frame(config)

    # Save if path provided
    if save_path:
        saved_path = save_image(frame, save_path)
        logger.info(f"Saved image to {saved_path}")

    # Convert to base64
    image_b64 = image_to_base64(frame)

    result = [
        TextContent(
            type="text",
            text=f"Captured image from device {device}. Image size: {frame.shape[1]}x{frame.shape[0]}."
            + (f" Saved to: {save_path}" if save_path else "")
        ),
        ImageContent(
            type="image",
            data=image_b64,
            mimeType="image/jpeg"
        ),
    ]

    return result


async def handle_count_faces(args: dict) -> list[TextContent | ImageContent]:
    """Handle count_faces tool call."""
    device = args.get("device", 1)
    return_image = args.get("return_image", False)

    logger.info(f"Counting faces from device {device}")

    # Capture frame
    config = CaptureConfig(device_index=device)
    frame = capture_frame(config)

    # Detect faces
    faces = detect_faces(frame)
    count = len(faces)

    logger.info(f"Detected {count} face(s)")

    result = [
        TextContent(
            type="text",
            text=f"Detected {count} face(s) in the image."
        )
    ]

    if return_image and count > 0:
        # Draw bounding boxes
        import cv2
        annotated = frame.copy()
        for bbox in faces:
            cv2.rectangle(
                annotated,
                (bbox.x, bbox.y),
                (bbox.x + bbox.w, bbox.y + bbox.h),
                (0, 255, 0),
                2
            )

        image_b64 = image_to_base64(annotated)
        result.append(
            ImageContent(
                type="image",
                data=image_b64,
                mimeType="image/jpeg"
            )
        )

    return result


async def handle_identify_faces(args: dict) -> list[TextContent | ImageContent]:
    """Handle identify_faces tool call."""
    device = args.get("device", 1)
    return_image = args.get("return_image", False)

    logger.info(f"Identifying faces from device {device}")

    # Capture frame
    config = CaptureConfig(device_index=device)
    frame = capture_frame(config)

    # Identify faces
    results = identify_faces(frame)

    # Format results
    if not results:
        text = "No faces detected in the image."
    else:
        lines = [f"Detected {len(results)} face(s):"]
        for bbox, label, confidence in results:
            identity = label or "unknown"
            lines.append(f"  - {identity} (confidence: {confidence:.2%}) at position ({bbox.x}, {bbox.y})")
        text = "\n".join(lines)

    logger.info(text)

    result = [TextContent(type="text", text=text)]

    if return_image and results:
        # Draw annotations
        import cv2
        annotated = frame.copy()
        for bbox, label, conf in results:
            cv2.rectangle(
                annotated,
                (bbox.x, bbox.y),
                (bbox.x + bbox.w, bbox.y + bbox.h),
                (0, 255, 0),
                2
            )
            text_label = f"{label or 'unknown'} ({conf:.2f})"
            cv2.putText(
                annotated,
                text_label,
                (bbox.x, bbox.y - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
                cv2.LINE_AA
            )

        image_b64 = image_to_base64(annotated)
        result.append(
            ImageContent(
                type="image",
                data=image_b64,
                mimeType="image/jpeg"
            )
        )

    return result


async def handle_describe_scene(args: dict) -> list[TextContent | ImageContent]:
    """Handle describe_scene tool call."""
    question = args.get("question", "What is happening in this scene?")
    device = args.get("device", 1)
    return_image = args.get("return_image", True)

    logger.info(f"Describing scene from device {device} with question: {question}")

    # Capture frame
    config = CaptureConfig(device_index=device)
    frame = capture_frame(config)

    # Get description
    answer = describe_image(frame, question)

    logger.info(f"VQA answer: {answer}")

    result = [
        TextContent(
            type="text",
            text=f"Question: {question}\n\nAnswer: {answer}"
        )
    ]

    if return_image:
        image_b64 = image_to_base64(frame)
        result.append(
            ImageContent(
                type="image",
                data=image_b64,
                mimeType="image/jpeg"
            )
        )

    return result


async def handle_list_cameras(args: dict) -> list[TextContent]:
    """Handle list_cameras tool call."""
    logger.info("Listing available cameras")

    import cv2
    devices = probe_devices(max_index=5, api_preference=cv2.CAP_AVFOUNDATION)

    if not devices:
        text = "No camera devices found."
    else:
        lines = [f"Found {len(devices)} camera device(s):"]
        for dev in devices:
            lines.append(f"  - Device {dev['index']}: {dev['name']}")
        text = "\n".join(lines)

    logger.info(text)

    return [TextContent(type="text", text=text)]


async def main():
    """Run the MCP server."""
    logger.info("Starting Camera Tool MCP Server")

    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
