# Jasmine · Royal Palace

A table for two on the Tonle Sap. The camera lifts above the boat to reveal the Moonlight Pavilion, the lawns and the lights of Phnom Penh.

A pixel animation by Kim Theara · Phnom Penh, Cambodia · 44 seconds · 1080 × 1920 · 30 fps

![Frame from Jasmine · Royal Palace](preview.png)

## Before you start

Download **Code → Download ZIP**, extract it and open the folder containing `main.py` in VS Code. Install the Microsoft Python extension. Open **Terminal → New Terminal** in this folder. Keep the two bundled fonts in `fonts/`.

Use Python 3.12 and an FFmpeg build with libx264 and ffprobe. No GPU, images, music or API keys are required. The export is silent. The scene is an artistic interpretation of the riverfront.

## macOS · Terminal or VS Code

With [Homebrew](https://brew.sh) installed, run the first line if you need Python or FFmpeg.

```sh
brew install python@3.12 ffmpeg
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py --seconds 5
open output/preview.mp4
```

For the full film and verification run

```sh
.venv/bin/python main.py
.venv/bin/python verify.py
open output/Jasmine.mp4
```

## Windows · PowerShell in VS Code

If needed, install Python and FFmpeg using Windows Package Manager.

```powershell
winget install --id Python.Python.3.12 -e
winget install --id Gyan.FFmpeg -e
```

Restart VS Code so it sees the new programs. No PowerShell activation or policy change is needed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --seconds 5
Invoke-Item .\output\preview.mp4
```

For the full film and verification run

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe verify.py
Invoke-Item .\output\Jasmine.mp4
```

## Live preview and local save

After setup, choose **Terminal → Run Task → Live preview and save MP4**. A 360 × 640 window shows the animation while the full 1080 × 1920 MP4 is saved. The preview follows rendering speed. Closing it early leaves the render running. Wait for **Saved** in the terminal.

For a five-second test, run the command for your system. Omit `--seconds 5` for the full film.

**macOS**

```sh
.venv/bin/python main.py --show --seconds 5
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe main.py --show --seconds 5
```

The popup needs `ffplay -version` to work in the same terminal. If it is missing, install an FFmpeg distribution with FFplay and restart VS Code. The video still saves without it. The default build task saves without a window.

## Finding your render

The full video is **output/Jasmine.mp4** inside this project. Subsequent runs replace the same file after encoding succeeds. Add `--output "output/take-2.mp4"` to save another take. For a slower computer add `--workers 1`. Wait for the **Saved** message before opening the film.

After setup, use **Terminal → Run Build Task** in VS Code for a full render. Select the interpreter inside `.venv` for code navigation.

## How the typing works

The editor reads and highlights the same `main.py` that runs the scene. The typing is a scheduled replay. The full program runs for every frame, including the helpers imported by the short script. Keep automatic formatting off for `main.py` so line breaks and timing stay aligned.

- `main.py` controls the pullback, shooting stars and layer order. Try moving the first star from `15.6` to `12.6`.
- `night.py` handles the camera, sky, river and editor. It blends neighboring frames before adding the sharp editor.
- `pavilion.py` draws the roof tiers and columns. `riverfront.py` places the skyline and bank.
- `deck.py` draws the boat. `people.py` draws passengers and walkers. `pixels.py` maps the scene onto a limited palette.

The 29 × 29 moon sprite is adapted from a portrait reference. The original photograph is not included.

`export.py` streams RGB frames into FFmpeg. `verify.py` checks typing against the source and decodes the complete movie to count all 1320 frames. It expects the default full filename.

## Troubleshooting

- Missing module — use the project Python path shown above for both installation and rendering.
- Missing encoder — check `ffmpeg -version` and `ffprobe -version` in a new terminal. Use a [full FFmpeg build](https://ffmpeg.org/download.html).
- Permission denied — close the video player and use a writable folder.
- Typing assertion after an edit — restore the original line breaks and shorten wide lines.

Font notices for DejaVu Sans Mono and Noto Sans Khmer are in `fonts/`. No soundtrack is distributed.
