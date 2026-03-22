#!/bin/bash

# One Company Robin 项目重启脚本
# 用法: ./restart.sh

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo "🚀 开始重启 One Company Robin 项目..."
echo ""

# 1. 停止并重启 Docker 容器
echo "📦 重启 Docker 容器 (PostgreSQL + Redis)..."
cd "$PROJECT_ROOT"
docker-compose down
docker-compose up -d
echo "✅ Docker 容器已启动"
echo ""

# 等待数据库就绪
echo "⏳ 等待数据库就绪..."
sleep 3
echo ""

# 2. 启动后端服务
echo "🔧 启动后端服务..."
cd "$BACKEND_DIR"

# 检查虚拟环境是否存在，不存在则创建
if [ ! -d "venv" ]; then
    echo "   创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境并安装依赖
source venv/bin/activate
pip install -q -r requirements.txt

# 在后台启动 uvicorn
nohup python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > "$PROJECT_ROOT/backend.log" 2>&1 &
echo "✅ 后端服务已启动 (http://localhost:8000)"
echo "   日志: $PROJECT_ROOT/backend.log"
echo ""

# 3. 启动前端服务
echo "🎨 启动前端服务..."
cd "$FRONTEND_DIR"

# 安装依赖（如果需要）
npm install -s

# 在后台启动 vite
nohup npm run dev > "$PROJECT_ROOT/frontend.log" 2>&1 &
echo "✅ 前端服务已启动 (http://localhost:5173)"
echo "   日志: $PROJECT_ROOT/frontend.log"
echo ""

echo "🎉 项目重启完成！"
echo ""
echo "服务地址:"
echo "  - 前端页面: http://localhost:5173"
echo "  - 后端 API: http://localhost:8000"
echo "  - 数据库:   localhost:5432"
echo "  - Redis:    localhost:6379"
echo ""
echo "查看日志:"
echo "  tail -f $PROJECT_ROOT/backend.log"
echo "  tail -f $PROJECT_ROOT/frontend.log"
echo ""
echo "停止服务:"
echo "  ./stop.sh"
