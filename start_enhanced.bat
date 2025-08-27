@echo off
echo 🧶 AI编织图案生成器 - 增强版启动
echo ===================================

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python已安装

REM 检查是否已激活虚拟环境
if not defined VIRTUAL_ENV (
    echo 🔄 激活虚拟环境...
    if exist venv\Scripts\activate.bat (
        call venv\Scripts\activate.bat
        echo ✅ 虚拟环境已激活
    ) else (
        echo ⚠️  虚拟环境不存在，使用系统Python
    )
) else (
    echo ✅ 虚拟环境已激活
)

REM 检查必要的目录
if not exist uploads mkdir uploads
if not exist output mkdir output
echo ✅ 工作目录已准备

REM 显示增强功能说明
echo.
echo 🌟 增强功能亮点:
echo   • 高质量图像处理 (标准/高质量/超高质量)
echo   • 手工风格图案生成
echo   • 有机间距和细节增强
echo   • 颜色渐变保留
echo   • 复杂度和难度自动评估
echo   • 多种可视化预览模式
echo   • 详细的编织指导
echo.

REM 询问启动模式
echo 请选择启动模式:
echo 1. 启动Web应用 (推荐)
echo 2. 运行增强功能演示
echo 3. 查看帮助信息
echo.
set /p choice="请输入选择 (1-3): "

if "%choice%"=="1" goto start_web
if "%choice%"=="2" goto run_demo
if "%choice%"=="3" goto show_help
goto invalid_choice

:start_web
echo.
echo 🚀 启动Web应用...
echo 增强功能已集成到Web界面中
echo 访问 http://localhost:5000 开始使用
echo.
echo 💡 使用提示:
echo   • 选择"高质量"或"超高质量"模式获得最佳效果
echo   • 启用"有机间距"和"细节增强"选项
echo   • 适当调整图案尺寸以获得更好的细节
echo.
python app.py
goto end

:run_demo
echo.
echo 🧪 运行增强功能演示...
echo 这将生成示例图案并展示各种质量模式的效果
echo.
python demo_enhanced.py
echo.
echo 演示完成！查看生成的HTML文件了解详细效果。
pause
goto end

:show_help
echo.
echo 📖 增强功能帮助
echo ================
echo.
echo 质量模式说明:
echo   标准质量  - 快速处理，适合预览
echo   高质量    - 平衡质量和速度，推荐日常使用
echo   超高质量  - 最佳效果，手工风格，处理时间较长
echo.
echo 处理选项:
echo   保留颜色渐变 - 创建平滑的颜色过渡效果
echo   有机间距     - 模拟手工编织的自然不规则性
echo   细节增强     - 增强图案的细节和锐度
echo.
echo 输出特性:
echo   • 多种预览模式 (网格、针目、图表、统计)
echo   • 详细的编织指导和难度评估
echo   • 纱线用量和时间估算
echo   • 质量评估和改进建议
echo.
echo 技术特性:
echo   • 智能颜色分析和映射
echo   • 高级图像处理算法
echo   • 机器学习增强的图案识别
echo   • 自适应质量优化
echo.
pause
goto end

:invalid_choice
echo ❌ 无效选择，请重新运行脚本
pause
goto end

:end
echo.
echo 感谢使用AI编织图案生成器增强版！
if defined VIRTUAL_ENV (
    echo 虚拟环境将保持激活状态
)
pause
