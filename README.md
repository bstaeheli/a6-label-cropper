# a6-label-cropper

Crops the shipping label out of a provider PDF (e.g. post.ch, usually an A4 page) and places it on an A6 portrait page. The label gets the largest possible size, either as-is or rotated 90 degrees clockwise. It sits 6 mm from the left edge and is centered vertically. Vector content stays vector. See `GLOSSARY.md` for terms.

The label is detected generically: the largest block of non-white content (content closer than ~5 mm merges). Instructions or footers elsewhere on the page are ignored.

## Installation

The only requirement is [uv](https://docs.astral.sh/uv/); Python dependencies are installed automatically on first run. The file-manager integrations call this checkout's `a6-label-cropper.py` by absolute path, so re-run the installer if you move the repository.

### macOS (Finder)

1. Install uv: `brew install uv`
2. Clone this repository and run:

       ./install-macos.sh

3. Restart Finder: `killall Finder`
4. Right-click PDFs in Finder > Quick Actions > "Auf A6 zuschneiden".

The installer writes the workflow to `~/Library/Services` (override with `SERVICES_DIR`) and enables it for the context menu.

### Linux (GNOME Files / Nautilus)

1. Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. Clone this repository and run:

       ./install-linux.sh

3. Restart Files: `nautilus -q`
4. Right-click PDFs in Files > Scripts > "Auf A6 zuschneiden".

The installer writes the script to `~/.local/share/nautilus/scripts` (override with `SCRIPTS_DIR`). Errors show as a desktop notification (`notify-send`).

## Usage

    ./a6-label-cropper.py file.pdf [more.pdf ...]

Writes `<name>_A6.pdf` next to each input (overwriting). Inputs already ending in `_A6.pdf` are skipped.

## Tests

    ./a6-label-cropper.py --selftest

Runs synthetic cases (raster, vector, extra text, blank page) and the redacted samples in `tests/`.
