#!/bin/bash
set -euo pipefail

# Only run in remote Claude Code environments
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

# Add dependency installation commands below as your project grows
# Examples:
#   npm install          # For Node.js projects
#   pip install -e .     # For Python projects
#   cargo build          # For Rust projects

echo "Session start hook completed"
