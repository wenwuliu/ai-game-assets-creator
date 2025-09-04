#!/bin/bash

echo "Starting AI Game Assets Creator Frontend..."

# 检查Node.js环境
if ! command -v node &> /dev/null; then
    echo "Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

# 检查npm
if ! command -v npm &> /dev/null; then
    echo "npm is not installed. Please install npm first."
    exit 1
fi

# 进入前端目录
cd frontend

# 安装依赖
echo "Installing dependencies..."
npm install

# 启动前端服务
echo "Starting frontend server..."
npm start
