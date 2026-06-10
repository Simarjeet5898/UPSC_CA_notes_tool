#!/bin/bash
# CA Extractor — One-click setup script
# Run this once: bash setup.sh

set -e

echo "=================================================="
echo "  CA Extractor — UPSC Current Affairs Note Maker"
echo "  Setup Script"
echo "=================================================="
echo ""

# ── Step 1: Install system dependencies ───────────────
echo "[ 1/5 ] Installing system dependencies..."
sudo apt update -q
sudo apt install -y python3-tk xdotool gnome-screenshot python3-pil tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin
pip install pillow --break-system-packages
echo "        ✓ Done"
echo ""

# ── Step 2: Install Ollama ─────────────────────────────
echo "[ 2/5 ] Installing Ollama..."
if command -v ollama &> /dev/null; then
    echo "        ✓ Ollama already installed, skipping"
else
    curl -fsSL https://ollama.com/install.sh | sh
    echo "        ✓ Done"
fi
echo ""

# ── Step 3: Pull the model ─────────────────────────────
echo "[ 3/5 ] Downloading AI model (gemma3:1b ~800MB, one time only)..."
ollama pull gemma3:1b
echo "        ✓ Done"
echo ""

# ── Step 4: Set up files ───────────────────────────────
echo "[ 4/5 ] Setting up files..."

# Create notes directory
mkdir -p ~/Documents/ca_notes

# Copy script to Documents
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR/ca_extractor.py" ~/Documents/ca_extractor.py

# Create the two trigger scripts
cat > ~/Documents/ca_capture.sh << 'EOF'
#!/bin/bash
sleep 0.1
python3 /home/$USER/Documents/ca_extractor.py --capture
EOF
chmod +x ~/Documents/ca_capture.sh

cat > ~/Documents/ca_ocr.sh << 'EOF'
#!/bin/bash
python3 /home/$USER/Documents/ca_extractor.py --ocr
EOF
chmod +x ~/Documents/ca_ocr.sh

# Fix username in ca_extractor.py
sed -i "s|/home/simar/|/home/$USER/|g" ~/Documents/ca_extractor.py

echo "        ✓ Done"
echo ""

# ── Step 5: Register keyboard shortcuts ───────────────
echo "[ 5/5 ] Registering keyboard shortcuts..."

# Ctrl+Alt+C — text capture
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings \
  "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/', \
    '/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom1/']"

gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name "CA Capture"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command "/home/$USER/Documents/ca_capture.sh"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding "<Control><Alt>c"

# Ctrl+Alt+X — OCR capture
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom1/ name "CA OCR Capture"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom1/ command "/home/$USER/Documents/ca_ocr.sh"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom1/ binding "<Control><Alt>x"

echo "        ✓ Done"
echo ""
echo "=================================================="
echo "  Setup complete!"
echo ""
echo "  Ctrl+Alt+C  →  Capture selected text"
echo "  Ctrl+Alt+X  →  OCR capture (scanned newspaper)"
echo ""
echo "  Notes saved to: ~/Documents/ca_notes/"
echo "=================================================="
