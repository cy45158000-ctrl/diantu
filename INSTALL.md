# 快速安装指南

## 系统要求

- Python 3.8 或更高版本
- Windows 10/11, macOS 10.15+, 或 Linux
- 至少 4GB RAM
- 1GB 可用磁盘空间

## 一键安装 (Windows)

1. 双击运行 `start.bat`
2. 脚本会自动：
   - 检查Python环境
   - 创建虚拟环境
   - 安装所有依赖
   - 启动Web应用

## 一键安装 (Linux/Mac)

1. 在终端中运行:
```bash
chmod +x start.sh
./start.sh
```

## 手动安装

### 1. 创建虚拟环境
```bash
python -m venv venv
```

### 2. 激活虚拟环境

Windows:
```cmd
venv\Scripts\activate
```

Linux/Mac:
```bash
source venv/bin/activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 启动应用
```bash
python app.py
```

### 5. 访问应用
打开浏览器访问: http://localhost:5000

## 常见问题

### Q: 提示缺少模块怎么办？
A: 确保已激活虚拟环境并安装了所有依赖：
```bash
pip install -r requirements.txt
```

### Q: 无法访问5000端口？
A: 检查防火墙设置，或更改app.py中的端口号

### Q: 图像处理失败？
A: 确保上传的图像格式正确(JPG, PNG, BMP)且文件大小小于16MB

### Q: 生成的模式不准确？
A: 尝试调整参数：
- 增加或减少最大颜色数
- 调整图案尺寸
- 选择不同的针法类型

## 支持的文件格式

### 输入格式
- JPG/JPEG
- PNG  
- BMP
- GIF

### 输出格式
- BMP - 编织机图像格式
- PAS - 编织机专用格式
- CSV - 数据表格式
- JSON - 结构化数据格式  
- TXT - 人类可读说明

## 性能优化建议

1. 对于大图像，建议先调整到合适尺寸
2. 减少颜色数量可以提高处理速度
3. 复杂图案可能需要更多处理时间

## 技术支持

如遇到问题，请检查：
1. Python版本是否正确
2. 所有依赖是否已安装
3. 输入文件是否有效
4. 系统资源是否充足
