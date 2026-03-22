#!/bin/bash

# One Company Robin 项目停止脚本
# 用法: ./stop.sh

echo "🛑 停止 One Company Robin 项目..."
echo ""

# 1. 停止前端服务 (vite)
echo "🎨 停止前端服务..."
pkill -f "vite" 2>/dev/null || true
echo "✅ 前端服务已停止"

# 2. 停止后端服务 (uvicorn)
echo "🔧 停止后端服务..."
pkill -f "uvicorn app.main:app" 2>/dev/null || true
echo "✅ 后端服务已停止"

# 3. 停止 Docker 容器
echo "📦 停止 Docker 容器..."
cd "$(dirname "$0")"
docker-compose down
echo "✅ Docker 容器已停止"

echo ""
echo "👋 项目已完全停止"
