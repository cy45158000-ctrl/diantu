#!/usr/bin/env python3
"""
袜子检测功能演示脚本
展示智能袜子形状检测和差异化图像处理的完整工作流程
"""

import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer
from src.pattern_generator.high_quality_generator import HighQualityPatternGenerator
from src.pattern_generator.pattern_visualizer import PatternVisualizer

def create_demo_images():
    """创建演示图像"""
    demo_dir = "demo_images"
    os.makedirs(demo_dir, exist_ok=True)
    
    print("🎨 创建演示图像...")
    
    # 1. 创建一个精美的袜子设计
    sock_img = Image.new('RGB', (400, 500), 'white')
    draw = ImageDraw.Draw(sock_img)
    
    # 袜子轮廓（更真实的形状）
    # 脚趾部分
    draw.ellipse([80, 350, 320, 480], fill='lightblue', outline='navy', width=4)
    # 脚跟部分
    draw.ellipse([50, 300, 200, 400], fill='lightblue', outline='navy', width=4)
    # 脚踝部分
    draw.rectangle([120, 200, 280, 350], fill='lightblue', outline='navy', width=4)
    # 小腿部分
    draw.rectangle([130, 50, 270, 200], fill='lightblue', outline='navy', width=4)
    
    # 添加漂亮的图案
    # 心形图案
    for i, y in enumerate(range(80, 180, 25)):
        x_offset = 20 if i % 2 == 0 else 0
        for x in range(150 + x_offset, 250, 40):
            # 心形
            draw.ellipse([x-8, y-5, x+8, y+10], fill='red', outline='darkred', width=2)
            draw.ellipse([x+8, y-5, x+24, y+10], fill='red', outline='darkred', width=2)
            draw.polygon([(x, y+8), (x+16, y+25), (x+32, y+8)], fill='red', outline='darkred')
    
    # 条纹图案
    for y in range(220, 320, 15):
        draw.rectangle([140, y, 260, y+8], fill='yellow', outline='orange', width=1)
    
    sock_path = os.path.join(demo_dir, "demo_sock_design.png")
    sock_img.save(sock_path)
    
    # 2. 创建一个漂亮的风景图
    landscape_img = Image.new('RGB', (400, 500), 'lightblue')
    draw = ImageDraw.Draw(landscape_img)
    
    # 天空渐变（简化）
    for y in range(0, 250):
        color = (135 + y//3, 206 + y//5, 235)
        draw.rectangle([0, y, 400, y+1], fill=color)
    
    # 山脉
    mountain_points = [(0, 350), (100, 200), (200, 250), (300, 180), (400, 220), (400, 500), (0, 500)]
    draw.polygon(mountain_points, fill='darkgreen', outline='green')
    
    # 太阳
    draw.ellipse([280, 50, 350, 120], fill='gold', outline='orange', width=3)
    
    # 云朵
    for x, y in [(50, 80), (250, 60), (150, 100)]:
        draw.ellipse([x, y, x+80, y+40], fill='white', outline='lightgray', width=2)
        draw.ellipse([x+20, y-10, x+60, y+30], fill='white', outline='lightgray', width=2)
    
    # 树木
    for x in range(50, 350, 60):
        # 树干
        draw.rectangle([x+15, 300, x+25, 380], fill='brown')
        # 树冠
        draw.ellipse([x, 250, x+40, 320], fill='green', outline='darkgreen', width=2)
    
    landscape_path = os.path.join(demo_dir, "demo_landscape.png")
    landscape_img.save(landscape_path)
    
    print(f"✅ 演示图像已创建:")
    print(f"   🧦 袜子设计: {sock_path}")
    print(f"   🏔️ 风景图片: {landscape_path}")
    
    return [sock_path, landscape_path]

def demo_sock_detection_workflow(image_path):
    """演示袜子检测工作流程"""
    print(f"\n🔍 分析图像: {os.path.basename(image_path)}")
    print("-" * 50)
    
    # 初始化组件
    analyzer = EnhancedImageAnalyzer()
    generator = HighQualityPatternGenerator()
    visualizer = PatternVisualizer()
    
    # 分析参数
    parameters = {
        'max_colors': 8,
        'target_width': 150,
        'target_height': 150,
        'quality_mode': 'high',
        'preserve_details': True,
        'organic_style': True
    }
    
    try:
        # 执行增强分析（包含袜子检测）
        print("📊 执行图像分析...")
        analysis_result = analyzer.analyze_image_enhanced(image_path, parameters)
        
        # 显示袜子检测结果
        if 'sock_detection' in analysis_result:
            sock_info = analysis_result['sock_detection']
            print(f"👁️ 袜子检测结果:")
            print(f"   是否为袜子: {'✅ 是' if sock_info['is_sock'] else '❌ 否'}")
            print(f"   置信度: {sock_info['confidence']:.1%}")
            print(f"   检测方法: {sock_info['detection_method']}")
            print(f"   处理模式: {sock_info['processing_mode']}")
        
        # 生成高质量模式
        print("🎨 生成点阵模式...")
        pattern_result = generator.generate_high_quality_pattern(analysis_result, parameters)
        
        # 显示处理结果统计
        print(f"📈 处理结果:")
        print(f"   使用颜色数: {len(analysis_result['color_analysis']['palette'])} 种")
        print(f"   目标尺寸: {analysis_result['target_dimensions']}")
        print(f"   质量评分: {pattern_result.get('quality_assessment', {}).get('overall_quality', 'N/A')}")
        
        # 生成预览
        print("🖼️ 生成预览图...")
        previews = visualizer.create_high_quality_preview(pattern_result, 'detailed')
        
        return {
            'success': True,
            'sock_detection': sock_info if 'sock_detection' in analysis_result else None,
            'analysis': analysis_result,
            'pattern': pattern_result,
            'previews': previews
        }
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        return {'success': False, 'error': str(e)}

def main():
    """主演示函数"""
    print("🧦 AI袜子设计转换工具 - 智能袜子检测演示")
    print("=" * 60)
    print("功能特点:")
    print("• 智能识别图像中的袜子形状")
    print("• 袜子图像：提取图案区域进行处理")
    print("• 非袜子图像：处理完整图像内容")
    print("• 生成高质量手工风格点阵图案")
    print("=" * 60)
    
    try:
        # 创建演示图像
        demo_images = create_demo_images()
        
        # 演示每个图像的处理流程
        results = []
        for image_path in demo_images:
            result = demo_sock_detection_workflow(image_path)
            results.append(result)
        
        # 总结演示结果
        print("\n🎯 演示总结")
        print("=" * 30)
        
        sock_detected_count = 0
        successful_processing = 0
        
        for i, result in enumerate(results):
            image_name = os.path.basename(demo_images[i])
            if result['success']:
                successful_processing += 1
                if result.get('sock_detection', {}).get('is_sock', False):
                    sock_detected_count += 1
                    status = "🧦 袜子检测并图案提取"
                else:
                    status = "🖼️ 非袜子图像完整处理"
            else:
                status = "❌ 处理失败"
            
            print(f"{i+1}. {image_name}: {status}")
        
        print(f"\n📊 统计信息:")
        print(f"   总图像数: {len(demo_images)}")
        print(f"   检测到袜子: {sock_detected_count}")
        print(f"   成功处理: {successful_processing}")
        print(f"   成功率: {successful_processing/len(demo_images)*100:.1f}%")
        
        print("\n🌟 袜子检测功能演示完成！")
        print("💡 建议：现在可以通过Web界面上传真实的袜子图片进行测试")
        print("🌐 Web界面地址: http://127.0.0.1:5000")
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
