#!/bin/bash

# Script to automatically set ports to public visibility in GitHub Codespaces
# This is a workaround until the devcontainer rebuild takes effect

echo "Setting ports to public visibility..."

# Use GitHub CLI to set port visibility if available
if command -v gh &> /dev/null; then
    gh codespace ports visibility 8000:public -c $CODESPACE_NAME 2>/dev/null || echo "Could not set port 8000 via gh CLI"
    gh codespace ports visibility 5500:public -c $CODESPACE_NAME 2>/dev/null || echo "Could not set port 5500 via gh CLI"
fi

# Alternative: Use VS Code CLI if available
if command -v code &> /dev/null; then
    # Try to update port attributes via VS Code settings
    echo "Attempting to configure via VS Code..."
fi

echo ""
echo "  Note: Port visibility may need to be set manually in current session."
echo "   For automatic public ports in future sessions:"
echo "   1. Commit the updated .devcontainer/devcontainer.json"
echo "   2. Rebuild container: Ctrl+Shift+P → 'Codespaces: Rebuild Container'"
echo "   3. Or create a new Codespace"
echo ""
