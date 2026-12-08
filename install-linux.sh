#!/bin/sh
# Installs "Auf A6 zuschneiden" into GNOME Files (Nautilus): right-click PDFs > Scripts.
# Target dir defaults to ~/.local/share/nautilus/scripts; override with SCRIPTS_DIR for testing.
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
DIR="${SCRIPTS_DIR:-$HOME/.local/share/nautilus/scripts}"
mkdir -p "$DIR"
T="$DIR/Auf A6 zuschneiden"

# Nautilus passes the selected files as arguments, relative to the current folder.
# Its PATH often lacks ~/.local/bin, where the uv installer puts uv.
cat > "$T" <<EOF
#!/bin/sh
export PATH="\$HOME/.local/bin:\$HOME/.cargo/bin:/usr/local/bin:\$PATH"
out=\$("$HERE/a6-label-cropper.py" "\$@" 2>&1) || notify-send "Auf A6 zuschneiden" "\$out" 2>/dev/null || true
EOF
chmod +x "$T"
echo "Installed: $T"
