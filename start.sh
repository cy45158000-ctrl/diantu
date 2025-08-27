#!/bin/bash

echo "========================================"
echo "AI袜子设计转换工具 - Linux/Mac启动脚本"
echo "========================================"

# 检查Python环境
echo "检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

python3 --version

# 检查虚拟环境
echo ""
echo "检查虚拟环境..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo ""
echo "安装依赖包..."
pip install -r requirements.txt

# 创建必要目录
echo ""
echo "创建必要的目录..."
mkdir -p uploads
mkdir -p outputs
mkdir -p static
mkdir -p templates

# 启动应用
echo ""
echo "启动Web应用..."
echo "应用将在 http://localhost:5000 运行"
echo "按 Ctrl+C 停止服务器"
echo ""

python app.py
