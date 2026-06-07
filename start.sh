#!/bin/bash

echo "================================"
echo "培训签到与证书发放系统 - 启动脚本"
echo "================================"
echo ""

# 检查是否在项目根目录
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "错误：请在项目根目录运行此脚本"
    exit 1
fi

# 启动后端
echo "1. 启动后端服务..."
cd backend

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "   创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境并安装依赖
source venv/bin/activate
echo "   安装后端依赖..."
pip install -q -r requirements.txt

# 启动后端服务（后台运行）
echo "   启动后端服务（端口 8000）..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "   后端服务已启动（PID: $BACKEND_PID）"

cd ..

# 启动前端
echo ""
echo "2. 启动前端服务..."
cd frontend

# 检查node_modules是否存在
if [ ! -d "node_modules" ]; then
    echo "   安装前端依赖..."
    npm install
fi

# 启动前端服务（后台运行）
echo "   启动前端服务（端口 3000）..."
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   前端服务已启动（PID: $FRONTEND_PID）"

cd ..

echo ""
echo "================================"
echo "启动完成！"
echo "================================"
echo ""
echo "后端服务：http://localhost:8000"
echo "后端API文档：http://localhost:8000/docs"
echo "前端服务：http://localhost:3000"
echo ""
echo "测试账号："
echo "  管理员：admin / admin123"
echo "  讲师：instructor1 / 123456"
echo "  学员：student1 / 123456"
echo ""
echo "日志文件："
echo "  后端日志：backend.log"
echo "  前端日志：frontend.log"
echo ""
echo "停止服务："
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
