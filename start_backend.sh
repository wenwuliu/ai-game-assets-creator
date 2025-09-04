#!/bin/bash

echo "Starting AI Game Assets Creator Backend..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "Python3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "Installing dependencies..."
pip install -r requirements.txt

# 启动后端服务
echo "Starting backend server..."
cd backend
uvicorn main:app --host 0.0.0.0 --port 8293 --reload
