"""Stream RGB frames to FFmpeg, keeping the last good render on failure."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def font_path(name):
    return str(ROOT / "fonts" / name)


def encode(frames, filename, fps, length):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--seconds", type=int, default=length, help="Render the first N whole seconds"
    )
    parser.add_argument("--output", type=Path, help="Destination MP4")
    parser.add_argument(
        "--workers", type=int, default=min(os.cpu_count() or 1, 4), choices=range(1, 9)
    )
    args = parser.parse_args()
    if not 1 <= args.seconds <= length:
        parser.error(f"Choose 1 to {length} seconds")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        parser.error("Install FFmpeg and restart VS Code. See README.md.")
    target = (
        (
            args.output
            or ROOT / "output" / (filename if args.seconds == length else "preview.mp4")
        )
        .expanduser()
        .resolve()
    )
    if target.suffix.lower() != ".mp4":
        parser.error("Output must end in .mp4")
    target.parent.mkdir(parents=True, exist_ok=True)
    total = args.seconds * fps
    with TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder) / "render.mp4"
        cmd = [
            ffmpeg,
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(temp),
        ]
        print(f"Rendering {target}", flush=True)
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            try:
                count = 0
                for count, data in enumerate(frames(total, args.workers), 1):
                    if len(data) != 1080 * 1920 * 3:
                        raise ValueError(f"Invalid RGB frame {count}")
                    proc.stdin.write(data)
                    if count % fps == 0:
                        print(f"{count}/{total}", flush=True)
                proc.stdin.close()
            except BrokenPipeError:
                raise SystemExit("FFmpeg stopped. See its error above.") from None
        if proc.returncode or count != total:
            raise SystemExit("Incomplete render. Check FFmpeg and free disk space.")
        temp.replace(target)
    print(f"Saved {target}")
