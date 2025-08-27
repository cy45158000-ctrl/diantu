#!/usr/bin/env python3
"""
完整系统测试脚本
测试袜子检测、专业处理和图像优化的完整流程
"""

import os
import sys
import json
import base64
from PIL import Image
import numpy as np

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer
from src.image_processor.image_optimizer import ImageOutputOptimizer, create_optimization_preset

def create_test_sock_image(width=400, height=300):
    """创建一个测试袜子图像"""
    # 创建一个简单的袜子形状图像
    img = Image.new('RGB', (width, height), 'white')
    pixels = img.load()
    
    # 绘制袜子形状（简化的脚踝袜形状）
    center_x, center_y = width // 2, height // 2
    
    for y in range(height):
        for x in range(width):
            # 创建一个类似袜子的椭圆形状
            dx = (x - center_x) / (width * 0.3)
            dy = (y - center_y) / (height * 0.4)
            
            if dx*dx + dy*dy < 1:
                # 袜子主体 - 蓝色
                pixels[x, y] = (50, 100, 200)
                
                # 添加一些图案
                if (x + y) % 20 < 10:
                    pixels[x, y] = (200, 100, 50)
    
    return img

def create_test_regular_image(width=400, height=300):
    """创建一个测试常规图像（不是袜子）"""
    img = Image.new('RGB', (width, height), 'white')
    pixels = img.load()
    
    # 创建彩虹图案
    for y in range(height):
        for x in range(width):
            r = int(255 * (x / width))
            g = int(255 * (y / height))
            b = int(255 * ((x + y) / (width + height)))
            pixels[x, y] = (r, g, b)
    
    return img

def test_complete_workflow():
    """测试完整的工作流程"""
    print("=== 完整系统测试 ===\n")
    
    analyzer = EnhancedImageAnalyzer()
    
    # 测试1: 袜子图像处理
    print("1. 测试袜子图像处理...")
    sock_img = create_test_sock_image()
    sock_img.save('test_sock.png')
    
    try:
        # 分析袜子图像
        parameters = {
            'max_colors': 8,
            'target_width': 50,
            'target_height': 50,
            'stitch_type': 'knit',
            'quality_mode': 'professional',
            'optimization_preset': 'pattern_knitting'
        }
        
        result = analyzer.analyze_image_enhanced('test_sock.png', parameters)
        
        print("✓ 袜子图像分析成功")
        
        # 检查袜子检测结果
        if result.get('sock_detection'):
            detection = result['sock_detection']
            print(f"  - 检测置信度: {detection['confidence']:.1%}")
            print(f"  - 检测方法: {detection['method']}")
            print(f"  - 是否为袜子: {detection['is_sock']}")
        
        # 检查专业处理结果
        if result.get('professional_processing'):
            prof = result['professional_processing']
            print(f"  - 图案提取: {'成功' if prof['pattern_extracted'] else '失败'}")
            print(f"  - 对称生成: {'已完成' if prof['symmetry_generated'] else '未完成'}")
            print(f"  - 智能补全: {'已完成' if prof['pattern_completed'] else '未完成'}")
        
        # 检查优化结果
        if result.get('optimization_info'):
            opt = result['optimization_info']
            print(f"  - 输出格式: {opt['output_format']}")
            print(f"  - 分辨率: {opt['resolution']}")
            print(f"  - 应用的优化: {', '.join(opt['applied_optimizations'])}")
        
    except Exception as e:
        print(f"✗ 袜子图像处理失败: {e}")
    
    print()
    
    # 测试2: 常规图像处理
    print("2. 测试常规图像处理...")
    regular_img = create_test_regular_image()
    regular_img.save('test_regular.png')
    
    try:
        # 分析常规图像
        parameters = {
            'max_colors': 12,
            'target_width': 40,
            'target_height': 40,
            'stitch_type': 'cross_stitch',
            'quality_mode': 'standard',
            'optimization_preset': 'web_optimized'
        }
        
        result = analyzer.analyze_image_enhanced('test_regular.png', parameters)
        
        print("✓ 常规图像分析成功")
        
        # 检查袜子检测结果
        if result.get('sock_detection'):
            detection = result['sock_detection']
            print(f"  - 检测置信度: {detection['confidence']:.1%}")
            print(f"  - 是否为袜子: {detection['is_sock']}")
        
        # 检查优化结果
        if result.get('optimization_info'):
            opt = result['optimization_info']
            print(f"  - 输出格式: {opt['output_format']}")
            print(f"  - 分辨率: {opt['resolution']}")
            print(f"  - 应用的优化: {', '.join(opt['applied_optimizations'])}")
        
    except Exception as e:
        print(f"✗ 常规图像处理失败: {e}")
    
    print()
    
    # 测试3: 优化预设测试
    print("3. 测试不同优化预设...")
    presets = ['web_optimized', 'print_quality', 'small_file', 'pattern_knitting']
    
    for preset in presets:
        try:
            parameters = {
                'max_colors': 6,
                'target_width': 30,
                'target_height': 30,
                'optimization_preset': preset
            }
            
            result = analyzer.analyze_image_enhanced('test_sock.png', parameters)
            
            if result.get('optimization_info'):
                opt = result['optimization_info']
                print(f"  ✓ {preset}: {opt['output_format']}, {opt['file_size']}")
            else:
                print(f"  - {preset}: 无优化信息")
                
        except Exception as e:
            print(f"  ✗ {preset}: {e}")
    
    print()
    
    # 清理测试文件
    for file in ['test_sock.png', 'test_regular.png']:
        if os.path.exists(file):
            os.remove(file)
    
    print("=== 测试完成 ===")

def test_optimization_standalone():
    """单独测试优化功能"""
    print("=== 优化功能测试 ===\n")
    
    optimizer = ImageOutputOptimizer()
    
    # 创建测试图像
    test_img = create_test_sock_image(200, 150)
    test_img.save('test_optimization.png')
    
    # 测试不同预设
    presets = {
        'web_optimized': "网页优化",
        'print_quality': "打印质量",
        'small_file': "小文件",
        'pattern_knitting': "编织图案"
    }
    
    for preset_key, preset_name in presets.items():
        print(f"测试 {preset_name} 预设...")
        try:
            # 转换PIL图像为numpy数组
            img_array = np.array(test_img)
            
            # 创建参数
            parameters = create_optimization_preset(preset_key)
            
            # 优化图像
            result = optimizer.optimize_image_output(img_array, parameters)
            
            if 'optimized_image' in result:
                print(f"  ✓ 优化成功")
                print(f"  - 输出格式: {result.get('output_format', 'PNG')}")
                print(f"  - 分辨率: {result.get('resolution', 'N/A')}")
                print(f"  - 颜色深度: {result.get('color_depth', 'N/A')}")
                print(f"  - 应用的优化: {', '.join(result.get('applied_optimizations', []))}")
                
                # 保存优化后的图像进行检查
                optimized_image = Image.fromarray(result['optimized_image'])
                output_file = f'optimized_{preset_key}.png'
                optimized_image.save(output_file)
                print(f"  - 保存为: {output_file}")
            else:
                print(f"  ✗ 优化失败")
                
        except Exception as e:
            print(f"  ✗ 优化失败: {e}")
        
        print()
    
    # 清理
    if os.path.exists('test_optimization.png'):
        os.remove('test_optimization.png')
    
    print("=== 优化测试完成 ===")

if __name__ == "__main__":
    test_complete_workflow()
    print()
    test_optimization_standalone()
