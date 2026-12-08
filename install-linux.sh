#!/bin/sh
# Installs "Crop label to A6" for Linux file managers (right-click PDFs):
#   GNOME Files (Nautilus): Scripts > Crop label to A6
#   KDE Dolphin:            Crop label to A6 (service menu)
# Installs into $XDG_DATA_HOME (default ~/.local/share); override it for testing.
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
NAME="Crop label to A6"

# Shared wrapper. File managers pass the selected files as arguments.
# Their PATH often lacks ~/.local/bin, where the uv installer puts uv.
RUN="$DATA/a6-label-cropper/run"
mkdir -p "$(dirname "$RUN")"
cat > "$RUN" <<EOF
#!/bin/sh
export PATH="\$HOME/.local/bin:\$HOME/.cargo/bin:/usr/local/bin:\$PATH"
out=\$("$HERE/a6-label-cropper.py" "\$@" 2>&1) || notify-send "$NAME" "\$out" 2>/dev/null || true
EOF
chmod +x "$RUN"

# GNOME Files (Nautilus)
mkdir -p "$DATA/nautilus/scripts"
ln -sf "$RUN" "$DATA/nautilus/scripts/$NAME"

# KDE Dolphin; local service menus must be executable.
MENU="$DATA/kio/servicemenus/a6-label-cropper.desktop"
mkdir -p "$(dirname "$MENU")"
cat > "$MENU" <<EOF
[Desktop Entry]
Type=Service
MimeType=application/pdf;
Actions=crop;
X-KDE-Priority=TopLevel

[Desktop Action crop]
Name=$NAME
Icon=document-print
Exec="$RUN" %F
EOF
chmod +x "$MENU"

echo "Installed: $RUN (Nautilus script, Dolphin service menu)"
