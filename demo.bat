@echo off
chcp 65001 >nul
color 0B
title 袜子检测功能演示

echo ████████████████████████████████████████████████████████
echo ██                                                    ██
echo ██       🧦 袜子检测功能演示                          ██
echo ██                                                    ██
echo ████████████████████████████████████████████████████████
echo.

echo 🚀 启动演示程序...
echo.

call venv\Scripts\activate.bat

python demo_sock_detection.py

echo.
echo ────────────────────────────────────────────────────────
if %errorlevel% equ 0 (
    color 0A
    echo ✅ 演示完成
    echo.
    echo 💡 现在您可以:
    echo   • 双击 start.bat 启动Web界面
    echo   • 在 demo_images 文件夹查看生成的测试图片
    echo   • 查看 sock_detection_test_report.json 了解详细结果
) else (
    color 0C
    echo ❌ 演示运行失败
)

echo.
pause
