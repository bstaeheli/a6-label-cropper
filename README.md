# post-etikette

Crops the shipping label out of a provider PDF (e.g. post.ch, usually an A4 page) and places it on an A6 portrait page. The label gets the largest possible size, either as-is or rotated 90 degrees clockwise. It sits 6 mm from the left edge and is centered vertically. Vector content stays vector. See `GLOSSARY.md` for terms.

The label is detected generically: the largest block of non-white content (content closer than ~5 mm merges). Instructions or footers elsewhere on the page are ignored.

## Usage

Requires [uv](https://docs.astral.sh/uv/); dependencies are installed automatically.

    ./etikette.py file.pdf [more.pdf ...]

Writes `<name>_A6.pdf` next to each input (overwriting). Inputs already ending in `_A6.pdf` are skipped.

## Finder Quick Action

    ./install-quick-action.sh

Installs "Auf A6 zuschneiden" into `~/Library/Services`. Right-click PDFs in Finder > Quick Actions. It calls this checkout's `etikette.py` by absolute path, so re-run the installer if you move the repo. Set `SERVICES_DIR` to install elsewhere.

## Tests

    ./etikette.py --selftest

Runs synthetic cases (raster, vector, extra text, blank page) and the redacted samples in `tests/`.

## GNOME Files (Nautilus)

    ./install-nautilus-script.sh

Installs "Auf A6 zuschneiden" into `~/.local/share/nautilus/scripts`. Right-click PDFs in Files > Scripts. Errors show as a desktop notification (`notify-send`). Like the Finder action, it calls this checkout's `etikette.py` by absolute path. Set `SCRIPTS_DIR` to install elsewhere.
