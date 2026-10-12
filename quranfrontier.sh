#!/bin/bash
# QuranFrontier — Quick Start
# Single command to launch any mode

set -e
cd "$(dirname "$0")"

case "${1:-serve}" in
  serve)
    echo "🕌 QuranFrontier HTTP Server"
    echo "   OpenAI:     http://localhost:8788/v1/chat/completions"
    echo "   Anthropic:  http://localhost:8788/v1/messages"
    echo "   Google:     http://localhost:8788/v1/models/quranfrontier/mizan-v5:generateContent"
    echo "   Agent:      http://localhost:8788/v1/agent/run"
    echo "   Tools:      http://localhost:8788/v1/tools"
    echo ""
    python3 tools/entrypoints/quranfrontier_agent.py serve
    ;;
  mcp)
    echo "🕌 QuranFrontier MCP Server (stdio)"
    python3 tools/entrypoints/quranfrontier_agent.py mcp
    ;;
  chat)
    python3 tools/entrypoints/quranfrontier_agent.py chat
    ;;
  bench)
    python3 tools/entrypoints/quranfrontier_agent.py bench
    ;;
  submit)
    python3 tools/entrypoints/quranfrontier_agent.py submit
    ;;
  test)
    echo "🧪 Running QuranFrontier test suite..."
    python3 -m pytest tests/ -x --tb=short -q
    ;;
  *)
    echo "Usage: ./quranfrontier.sh {serve|mcp|chat|bench|submit|test}"
    exit 1
    ;;
esac
