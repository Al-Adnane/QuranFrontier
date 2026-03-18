#!/bin/bash
# Global Installation Script for Qwen CLI (Homebrew-compatible)

set -e

echo "========================================"
echo "  Qwen CLI - Global Installation"
echo "========================================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"

echo "Project root: $PROJECT_ROOT"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 not found"
    exit 1
fi
echo "✓ Python 3 found: $(python3 --version)"

# Try pipx first (recommended)
if command -v pipx &> /dev/null; then
    echo ""
    echo "Installing with pipx (recommended)..."
    pipx install "$PROJECT_ROOT" --force
    echo "✓ Installed with pipx"
else
    # Check if pipx can be installed
    if command -v brew &> /dev/null; then
        echo ""
        echo "Installing pipx..."
        brew install pipx
        pipx ensurepath
        
        echo ""
        echo "Installing with pipx..."
        pipx install "$PROJECT_ROOT" --force
        echo "✓ Installed with pipx"
    else
        # Fallback: Install with --user flag
        echo ""
        echo "Installing with pip --user..."
        pip3 install --user -e "$PROJECT_ROOT"
        echo "✓ Installed with pip --user"
        echo ""
        echo "⚠ Make sure ~/.local/bin is in your PATH"
        echo "  Add to ~/.zshrc or ~/.bashrc:"
        echo "  export PATH=\$PATH:\$HOME/.local/bin"
    fi
fi

echo ""
echo "========================================"
echo "  Installation Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Restart your terminal or run: source ~/.zshrc"
echo "  2. Configure API key: qwen-cli config"
echo "  3. Verify models: qwen-cli verify --all"
echo ""
