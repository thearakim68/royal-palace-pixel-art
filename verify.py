"""Check the typing schedule and decode every video frame with FFprobe."""

import json
from pathlib import Path
import subprocess
import night as scene


def verify():
    root = Path(__file__).resolve().parent
    lines = (root / "main.py").read_text(encoding="utf-8").splitlines()
    expected = [
        (i, j)
        for i, line in enumerate(lines, 1)
        for j in range(len(line) - len(line.lstrip()) + 1, len(line) + 1)
    ]
    if [(i, j) for _, i, j in scene.events] != expected:
        raise ValueError("Typing does not match main.py")
    for frame, line, col in scene.events:
        if scene.position(frame)[:2] != (line, col):
            raise ValueError(f"Cursor mismatch at frame {frame}")
    movie = root / "output" / "Jasmine.mp4"
    if not movie.is_file():
        raise SystemExit("Run main.py without --seconds first.")
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_streams",
            "-of",
            "json",
            str(movie),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    if result.stderr.strip():
        raise ValueError(result.stderr)
    (stream,) = json.loads(result.stdout)["streams"]
    for key, value in dict(
        codec_name="h264",
        width=1080,
        height=1920,
        pix_fmt="yuv420p",
        avg_frame_rate="30/1",
        nb_read_frames="1320",
    ).items():
        if stream[key] != value:
            raise ValueError(f"{key} expected {value}, got {stream[key]}")
    print(f"Verified {len(expected)} keystrokes and 1320 frames in {movie.name}")


if __name__ == "__main__":
    verify()
