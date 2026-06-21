#!/bin/bash
# gem5 O3 Pipeline Trace Viewer - 一键启动
# 用法: ./start.sh [端口号，默认 8080]

PORT=${1:-8080}
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "====================================="
echo "  gem5 O3 Pipeline Trace Viewer"
echo "====================================="
echo ""
echo "  浏览器打开: http://localhost:${PORT}"
echo "  按 Ctrl+C 停止"
echo ""

cd "$SCRIPT_DIR"
python3 server.py "$PORT"
