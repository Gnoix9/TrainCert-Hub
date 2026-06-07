#!/bin/bash

echo "停止所有服务..."

# 查找并停止后端服务
BACKEND_PID=$(ps aux | grep "uvicorn app.main:app" | grep -v grep | awk '{print $2}')
if [ ! -z "$BACKEND_PID" ]; then
    kill $BACKEND_PID
    echo "后端服务已停止（PID: $BACKEND_PID）"
fi

# 查找并停止前端服务
FRONTEND_PID=$(ps aux | grep "vite" | grep -v grep | awk '{print $2}')
if [ ! -z "$FRONTEND_PID" ]; then
    kill $FRONTEND_PID
    echo "前端服务已停止（PID: $FRONTEND_PID）"
fi

echo "所有服务已停止"
