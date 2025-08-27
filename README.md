# AI袜子设计转换工具

一个AI驱动的工具，可以将详细的袜子设计转换为机器可读的编织模式。

## 功能特点

- **智能图案分析**: 自动分析上传图像中的颜色、布局和对象位置
- **多格式支持**: 支持JPG、PNG、BMP等多种图像格式输入
- **机器兼容输出**: 生成.bmp和.pas等编织机兼容的文件格式
- **灵活调整**: 支持不同针法类型、颜色变化和尺寸调整
- **用户友好界面**: 简单易用的Web界面

## 技术栈

- **后端**: Python Flask
- **图像处理**: OpenCV, PIL, NumPy
- **AI/ML**: scikit-learn, clustering algorithms
- **前端**: HTML, CSS, JavaScript
- **文件处理**: 自定义编织机格式转换器

## 项目结构

```
sock_design_converter/
├── app.py                 # Flask主应用
├── requirements.txt       # Python依赖
├── config/               # 配置文件
├── src/                  # 核心功能模块
│   ├── image_processor/  # 图像处理
│   ├── pattern_generator/ # 模式生成
│   └── file_converter/   # 文件格式转换
├── static/              # 静态文件
├── templates/           # HTML模板
├── uploads/             # 上传文件目录
├── outputs/             # 输出文件目录
└── tests/              # 测试文件
```

## 安装和运行

1. 安装依赖:
```bash
pip install -r requirements.txt
```

2. 运行应用:
```bash
python app.py
```

3. 访问 http://localhost:5000

## 使用方法

1. 上传袜子设计图片
2. 调整参数（尺寸、颜色数量等）
3. 生成点阵模式
4. 下载机器兼容格式文件

## 许可证

MIT License
