#!/usr/bin/env python3
"""
最终演示脚本 - 展示完整的袜子检测、专业处理和图像优化系统
"""

import os
import sys
from PIL import Image, ImageDraw
import numpy as np

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer

def create_demo_sock_image():
    """创建一个更真实的袜子形状图像用于演示"""
    width, height = 300, 400
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # 绘制袜子轮廓（脚踝袜形状）
    # 脚趾部分（椭圆）
    toe_left = width // 4
    toe_right = 3 * width // 4
    toe_top = height // 3
    toe_bottom = 2 * height // 3
    draw.ellipse([toe_left, toe_top, toe_right, toe_bottom], fill='lightblue', outline='darkblue', width=2)
    
    # 脚踝部分（矩形）
    ankle_left = width // 3
    ankle_right = 2 * width // 3
    ankle_top = height // 5
    ankle_bottom = toe_top + 20
    draw.rectangle([ankle_left, ankle_top, ankle_right, ankle_bottom], fill='lightblue', outline='darkblue', width=2)
    
    # 添加图案
    # 条纹图案
    for i in range(5):
        y = toe_top + i * 30
        draw.line([toe_left + 20, y, toe_right - 20, y], fill='red', width=4)
    
    # 圆点图案
    for i in range(3):
        for j in range(4):
            x = toe_left + 40 + j * 30
            y = toe_top + 20 + i * 30
            draw.ellipse([x-5, y-5, x+5, y+5], fill='yellow')
    
    return img

def create_demo_regular_image():
    """创建一个非袜子的装饰图案"""
    width, height = 250, 250
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # 创建几何图案
    center_x, center_y = width // 2, height // 2
    
    # 同心圆
    for i in range(5):
        radius = 20 + i * 25
        color = ['red', 'orange', 'yellow', 'green', 'blue'][i]
        draw.ellipse([center_x - radius, center_y - radius, 
                     center_x + radius, center_y + radius], 
                     outline=color, width=3)
    
    # 十字形图案
    draw.line([center_x, 50, center_x, height - 50], fill='purple', width=5)
    draw.line([50, center_y, width - 50, center_y], fill='purple', width=5)
    
    # 角落装饰
    for corner in [(50, 50), (width-50, 50), (50, height-50), (width-50, height-50)]:
        draw.rectangle([corner[0]-15, corner[1]-15, corner[0]+15, corner[1]+15], 
                      fill='darkgreen')
    
    return img

def run_final_demo():
    """运行最终演示"""
    print("=" * 60)
    print("    袜子图案识别与智能处理系统 - 最终演示")
    print("=" * 60)
    print()
    
    analyzer = EnhancedImageAnalyzer()
    
    # 演示1：袜子图像的专业处理
    print("🧦 演示1: 袜子图像的专业处理")
    print("-" * 40)
    
    sock_img = create_demo_sock_image()
    sock_img.save('demo_sock.png')
    
    sock_parameters = {
        'max_colors': 8,
        'target_width': 60,
        'target_height': 80,
        'quality_mode': 'professional',  # 触发专业模式
        'stitch_type': 'knit',
        'preserve_gradients': True,
        'optimization_preset': 'pattern_knitting'
    }
    
    try:
        sock_result = analyzer.analyze_image_enhanced('demo_sock.png', sock_parameters)
        
        print(f"✅ 袜子检测结果:")
        detection = sock_result['sock_detection']
        print(f"   - 是否为袜子: {detection['is_sock']}")
        print(f"   - 置信度: {detection['confidence']:.1%}")
        print(f"   - 检测方法: {detection['method']}")
        print(f"   - 处理模式: {detection['processing_mode']}")
        
        if sock_result.get('professional_processing'):
            prof = sock_result['professional_processing']
            print(f"\n🎨 专业处理结果:")
            print(f"   - 图案提取: {'✅ 成功' if prof['pattern_extracted'] else '❌ 失败'}")
            print(f"   - 对称生成: {'✅ 已完成' if prof['symmetry_generated'] else '❌ 未完成'}")
            print(f"   - 智能补全: {'✅ 已完成' if prof['pattern_completed'] else '❌ 未完成'}")
        
        opt_info = sock_result['optimization_info']
        print(f"\n📊 优化结果:")
        print(f"   - 输出格式: {opt_info['output_format']}")
        print(f"   - 分辨率: {opt_info['resolution']}")
        print(f"   - 文件大小: {opt_info['file_size']}")
        print(f"   - 应用的优化: {', '.join(opt_info['applied_optimizations'])}")
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
    
    print()
    
    # 演示2：常规图像处理
    print("🎨 演示2: 常规图像处理")
    print("-" * 40)
    
    regular_img = create_demo_regular_image()
    regular_img.save('demo_regular.png')
    
    regular_parameters = {
        'max_colors': 12,
        'target_width': 50,
        'target_height': 50,
        'quality_mode': 'high',
        'stitch_type': 'cross_stitch',
        'optimization_preset': 'web_optimized'
    }
    
    try:
        regular_result = analyzer.analyze_image_enhanced('demo_regular.png', regular_parameters)
        
        print(f"✅ 图像分析结果:")
        detection = regular_result['sock_detection']
        print(f"   - 是否为袜子: {detection['is_sock']}")
        print(f"   - 置信度: {detection['confidence']:.1%}")
        print(f"   - 处理模式: {detection['processing_mode']}")
        
        opt_info = regular_result['optimization_info']
        print(f"\n📊 优化结果:")
        print(f"   - 输出格式: {opt_info['output_format']}")
        print(f"   - 分辨率: {opt_info['resolution']}")
        print(f"   - 文件大小: {opt_info['file_size']}")
        print(f"   - 应用的优化: {', '.join(opt_info['applied_optimizations'])}")
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
    
    print()
    
    # 演示3：不同优化预设对比
    print("⚙️ 演示3: 优化预设对比")
    print("-" * 40)
    
    presets = {
        'web_optimized': '网页优化',
        'print_quality': '打印质量', 
        'small_file': '小文件',
        'pattern_knitting': '编织图案'
    }
    
    for preset_key, preset_name in presets.items():
        params = {
            'max_colors': 8,
            'target_width': 40,
            'target_height': 40,
            'optimization_preset': preset_key
        }
        
        try:
            result = analyzer.analyze_image_enhanced('demo_sock.png', params)
            opt_info = result['optimization_info']
            print(f"📋 {preset_name:12} | {opt_info['output_format']:4} | {opt_info['resolution']:8} | {opt_info['file_size']:8}")
            
        except Exception as e:
            print(f"📋 {preset_name:12} | 处理失败: {str(e)[:30]}")
    
    print()
    
    # 演示4：质量模式对比
    print("🎯 演示4: 质量模式对比")
    print("-" * 40)
    
    quality_modes = ['standard', 'high', 'professional']
    
    for quality in quality_modes:
        params = {
            'max_colors': 10,
            'target_width': 50,
            'target_height': 50,
            'quality_mode': quality,
            'optimization_preset': 'auto'
        }
        
        try:
            result = analyzer.analyze_image_enhanced('demo_sock.png', params)
            detection = result['sock_detection']
            opt_info = result['optimization_info']
            
            print(f"🎨 {quality:12} | 处理: {detection['processing_mode'][:15]:15} | {opt_info['file_size']:8}")
            
        except Exception as e:
            print(f"🎨 {quality:12} | 处理失败: {str(e)[:30]}")
    
    print()
    print("=" * 60)
    print("                      演示完成!")
    print("=" * 60)
    print("\n💡 系统特性总结:")
    print("   ✅ 智能袜子形状检测")
    print("   ✅ 专业袜子图案处理")
    print("   ✅ 多种优化预设")
    print("   ✅ 自适应质量控制")
    print("   ✅ 详细的优化报告")
    print("   ✅ 灵活的参数配置")
    
    # 清理测试文件
    for file in ['demo_sock.png', 'demo_regular.png']:
        if os.path.exists(file):
            os.remove(file)

if __name__ == "__main__":
    run_final_demo()
