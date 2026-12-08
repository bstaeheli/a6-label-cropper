#!/bin/sh
# Installs "Crop label to A6" into GNOME Files (Nautilus): right-click PDFs > Scripts.
# Target dir defaults to ~/.local/share/nautilus/scripts; override with SCRIPTS_DIR for testing.
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
DIR="${SCRIPTS_DIR:-$HOME/.local/share/nautilus/scripts}"
mkdir -p "$DIR"
T="$DIR/Crop label to A6"

# Nautilus passes the selected files as arguments, relative to the current folder.
# Its PATH often lacks ~/.local/bin, where the uv installer puts uv.
cat > "$T" <<EOF
#!/bin/sh
export PATH="\$HOME/.local/bin:\$HOME/.cargo/bin:/usr/local/bin:\$PATH"
out=\$("$HERE/a6-label-cropper.py" "\$@" 2>&1) || notify-send "Crop label to A6" "\$out" 2>/dev/null || true
EOF
chmod +x "$T"
echo "Installed: $T"
