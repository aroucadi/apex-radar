#!/usr/bin/env bash
# Apex Radar — One-Line POSIX Installer (macOS & Linux)
# Usage: curl -fsSL https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.sh | bash

set -e

echo "=========================================================="
echo "⚡ Apex Radar — One-Line Installer"
echo "=========================================================="

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required. Please install Python 3.10+."
    exit 1
fi

PY_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✓ Found Python $PY_VERSION"

# 2. Target Directory
TARGET_DIR="${HOME}/.apex-radar"
if [ -d "$TARGET_DIR" ]; then
    echo "Updating existing installation in $TARGET_DIR..."
    cd "$TARGET_DIR"
    git pull --quiet
else
    echo "Cloning Apex Radar into $TARGET_DIR..."
    git clone --depth 1 https://github.com/aroucadi/apex-radar.git "$TARGET_DIR"
    cd "$TARGET_DIR"
fi

# 3. Virtual Environment
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate
echo "Installing dependencies..."
pip install --upgrade pip --quiet
pip install -e . --quiet

# 4. Copy environment if missing
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
fi

echo "=========================================================="
echo "✓ Installation complete!"
echo "To start Apex Radar:"
echo "  cd $TARGET_DIR && source .venv/bin/activate"
echo "  python quickstart.py"
echo "=========================================================="
