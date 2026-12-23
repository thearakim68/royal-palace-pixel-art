"""Stream RGB frames to FFmpeg, keeping the last good render on failure."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from queue import Queue, Full
from threading import Thread

from PIL import Image

ROOT = Path(__file__).resolve().parent


def font_path(name):
    return str(ROOT / "fonts" / name)


class Preview:
    """Feed a separate player without making the encoder wait for the screen."""

    def __init__(self, title):
        self.pending = Queue(maxsize=1)
        self.worker = Thread(target=self.play, args=(title,), daemon=True)
        self.worker.start()

    def show(self, data):
        if self.worker.is_alive():
            try:
                self.pending.put_nowait(data)
            except Full:
                pass  # Skip a preview update, never an encoded frame.

    def play(self, title):
        command = [
            "ffplay",
            "-loglevel",
            "error",
            "-autoexit",
            "-window_title",
            title,
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "360x640",
            "-framerate",
            "30",
            "-probesize",
            "32",
            "-analyzeduration",
            "0",
            "-i",
            "pipe:0",
        ]
        try:
            with subprocess.Popen(command, stdin=subprocess.PIPE) as player:
                while player.poll() is None:
                    data = self.pending.get()
                    if data is None:
                        break
                    image = Image.frombytes("RGB", (1080, 1920), data)
                    player.stdin.write(image.reduce(3).tobytes())
        except FileNotFoundError:
            print("FFplay missing. Saving without preview. See README.md.", flush=True)
        except OSError:
            print("Preview closed. Saving continues.", flush=True)

    def close(self):
        try:
            self.pending.put(None, timeout=1)
        except Full:
            return
        self.worker.join(timeout=2)


def encode(frames, filename, fps, length):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--seconds", type=int, default=length, help="Render the first N whole seconds"
    )
    parser.add_argument("--output", type=Path, help="Destination MP4")
    parser.add_argument(
        "--workers", type=int, default=min(os.cpu_count() or 1, 4), choices=range(1, 9)
    )
    parser.add_argument(
        "--show", action="store_true", help="Show a live FFplay window while saving"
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
            preview = Preview(target.name) if args.show else None
            try:
                count = 0
                for count, data in enumerate(frames(total, args.workers), 1):
                    if len(data) != 1080 * 1920 * 3:
                        raise ValueError(f"Invalid RGB frame {count}")
                    proc.stdin.write(data)
                    if preview:
                        preview.show(data)
                    if count % fps == 0:
                        print(f"{count}/{total}", flush=True)
                proc.stdin.close()
            except BrokenPipeError:
                raise SystemExit("FFmpeg stopped. See its error above.") from None
            finally:
                if preview:
                    preview.close()
        if proc.returncode or count != total:
            raise SystemExit("Incomplete render. Check FFmpeg and free disk space.")
        temp.replace(target)
    print(f"Saved {target}")
