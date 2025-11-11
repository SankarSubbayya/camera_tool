"""
Typer-based CLI for camera_tool.

Commands:
- capture: Save a single frame to a file
- count: Count faces in a single captured frame
- identify: Identify faces (DeepFace if available)
- describe: Ask a VQA question via the Llava placeholder
"""

from __future__ import annotations

from pathlib import Path
import typer

from .camera import CaptureConfig, capture_frame, save_image
from .face import detect_faces, identify_faces
from .vqa import describe_image

app = typer.Typer(help="Camera tool CLI")


@app.command()
def capture(
    output: Path = typer.Argument(Path("frame.jpg"), help="Output image path"),
    device: int = typer.Option(1, "--device", "-d", help="Camera device index"),
):
    frame = capture_frame(CaptureConfig(device_index=device))
    path = save_image(frame, output)
    typer.echo(str(path))


@app.command()
def count(device: int = typer.Option(1, "--device", "-d", help="Camera device index")):
    frame = capture_frame(CaptureConfig(device_index=device))
    faces = detect_faces(frame)
    typer.echo(len(faces))


@app.command()
def identify(device: int = typer.Option(1, "--device", "-d", help="Camera device index")):
    frame = capture_frame(CaptureConfig(device_index=device))
    results = identify_faces(frame)
    # Print as simple lines: x,y,w,h\tlabel\tconfidence
    for bbox, label, conf in results:
        typer.echo(f"{bbox.x},{bbox.y},{bbox.w},{bbox.h}\t{label or 'unknown'}\t{conf:.3f}")


@app.command()
def describe(
    question: str = typer.Argument("What is happening in the scene?"),
    device: int = typer.Option(1, "--device", "-d", help="Camera device index"),
):
    frame = capture_frame(CaptureConfig(device_index=device))
    answer = describe_image(frame, question)
    typer.echo(answer)


def main():  # entry point
    app()


if __name__ == "__main__":
    main()


