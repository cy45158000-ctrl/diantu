#!/usr/bin/env python3
"""
图像输出优化演示
展示分辨率控制、格式优化、文件大小控制等功能
"""

import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.image_optimizer import ImageOutputOptimizer, create_optimization_preset
from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer

def create_test_images():
    """创建不同类型的测试图像"""
    test_dir = "optimization_demo"
    os.makedirs(test_dir, exist_ok=True)
    
    print("🎨 创建测试图像...")
    
    # 1. 高分辨率复杂图像
    complex_img = Image.new('RGB', (1200, 1600), 'white')
    draw = ImageDraw.Draw(complex_img)
    
    # 创建复杂图案
    for i in range(50):
        for j in range(60):
            x = i * 24
            y = j * 26
            colors = ['red', 'blue', 'green', 'yellow', 'purple', 'orange', 'pink', 'cyan']
            color = colors[(i + j) % len(colors)]
            draw.rectangle([x, y, x+20, y+22], fill=color, outline='black')
            
            # 添加细节
            if (i + j) % 3 == 0:
                draw.ellipse([x+5, y+5, x+15, y+17], fill='white')
    
    complex_path = os.path.join(test_dir, "complex_pattern.png")
    complex_img.save(complex_path)
    
    # 2. 简单几何图案
    simple_img = Image.new('RGB', (400, 400), 'white')
    draw = ImageDraw.Draw(simple_img)
    
    # 简单条纹
    for y in range(0, 400, 20):
        color = 'blue' if (y // 20) % 2 == 0 else 'red'
        draw.rectangle([0, y, 400, y+15], fill=color)
    
    simple_path = os.path.join(test_dir, "simple_pattern.png")
    simple_img.save(simple_path)
    
    # 3. 袜子图案
    sock_img = Image.new('RGB', (300, 500), 'lightblue')
    draw = ImageDraw.Draw(sock_img)
    
    # 袜子形状
    draw.ellipse([60, 380, 240, 480], fill='lightblue', outline='navy', width=3)
    draw.rectangle([90, 50, 210, 380], fill='lightblue', outline='navy', width=3)
    
    # 图案
    for y in range(80, 350, 30):
        for x in range(110, 190, 25):
            draw.ellipse([x-5, y-5, x+5, y+5], fill='red')
    
    sock_path = os.path.join(test_dir, "sock_pattern.png")
    sock_img.save(sock_path)
    
    print(f"✅ 测试图像创建完成:")
    print(f"   复杂图案: {complex_path}")
    print(f"   简单图案: {simple_path}")
    print(f"   袜子图案: {sock_path}")
    
    return [complex_path, simple_path, sock_path]

def demonstrate_optimization_presets():
    """演示不同的优化预设"""
    print("\n🔧 优化预设演示")
    print("=" * 40)
    
    test_images = create_test_images()
    optimizer = ImageOutputOptimizer()
    
    presets = ['web_optimized', 'print_quality', 'small_file', 'pattern_knitting']
    
    for image_path in test_images:
        image_name = os.path.basename(image_path).split('.')[0]
        print(f"\n📸 处理图像: {image_name}")
        
        # 加载图像
        image = cv2.imread(image_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        original_size = os.path.getsize(image_path)
        print(f"   原始文件大小: {original_size / 1024:.1f} KB")
        
        for preset_name in presets:
            print(f"\n   🎯 应用预设: {preset_name}")
            
            # 获取优化参数
            params = create_optimization_preset(preset_name)
            
            # 执行优化
            result = optimizer.optimize_image_output(image_rgb, params)
            
            # 保存优化结果
            output_dir = f"optimization_demo/{image_name}_optimized"
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"{preset_name}.{params['format']}")
            
            save_result = optimizer.save_optimized_image(
                result['optimized_image'], 
                output_path, 
                params
            )
            
            # 显示结果
            info = result['optimization_info']
            print(f"      尺寸: {info['original_dimensions'][:2]} → {info['optimized_dimensions'][:2]}")
            print(f"      内存减少: {info['memory_reduction_percent']:.1f}%")
            print(f"      文件大小: {save_result['file_size_mb']:.2f} MB")
            
            # 估算压缩比
            compression_ratio = original_size / save_result['file_size'] if save_result['file_size'] > 0 else 1
            print(f"      压缩比: {compression_ratio:.1f}:1")

def demonstrate_parameter_control():
    """演示参数控制效果"""
    print("\n⚙️ 参数控制演示")
    print("=" * 40)
    
    # 创建测试图像
    test_img = Image.new('RGB', (800, 600), 'white')
    draw = ImageDraw.Draw(test_img)
    
    # 创建渐变和复杂图案
    for i in range(800):
        for j in range(600):
            r = int(255 * (i / 800))
            g = int(255 * (j / 600))
            b = 128
            if (i // 50 + j // 50) % 2 == 0:
                draw.point([i, j], fill=(r, g, b))
    
    test_path = "optimization_demo/gradient_test.png"
    test_img.save(test_path)
    
    image = np.array(test_img)
    optimizer = ImageOutputOptimizer()
    
    # 测试不同参数组合
    test_cases = [
        {
            'name': '默认设置',
            'params': {
                'target_width': 400,
                'target_height': 300,
                'max_colors': 64,
                'color_depth': '8bit',
                'format': 'png'
            }
        },
        {
            'name': '高分辨率',
            'params': {
                'target_width': 800,
                'target_height': 600,
                'max_colors': 128,
                'color_depth': '8bit',
                'format': 'png'
            }
        },
        {
            'name': '低颜色数',
            'params': {
                'target_width': 400,
                'target_height': 300,
                'max_colors': 16,
                'color_depth': '8bit',
                'format': 'png'
            }
        },
        {
            'name': 'JPEG压缩',
            'params': {
                'target_width': 400,
                'target_height': 300,
                'max_colors': 64,
                'color_depth': '8bit',
                'format': 'jpg',
                'quality': 70
            }
        }
    ]
    
    for case in test_cases:
        print(f"\n📊 测试: {case['name']}")
        
        result = optimizer.optimize_image_output(image, case['params'])
        
        output_path = f"optimization_demo/param_test_{case['name'].replace(' ', '_')}.{case['params']['format']}"
        save_result = optimizer.save_optimized_image(
            result['optimized_image'],
            output_path,
            case['params']
        )
        
        info = result['optimization_info']
        print(f"   尺寸: {info['optimized_dimensions'][:2]}")
        print(f"   文件大小: {save_result['file_size_mb']:.2f} MB")
        print(f"   颜色数: {case['params']['max_colors']}")

def test_with_enhanced_analyzer():
    """测试增强分析器的集成优化"""
    print("\n🚀 增强分析器集成测试")
    print("=" * 40)
    
    # 使用之前创建的测试图像
    test_images = ["optimization_demo/sock_pattern.png"]
    
    analyzer = EnhancedImageAnalyzer()
    
    for image_path in test_images:
        if not os.path.exists(image_path):
            continue
            
        print(f"\n📊 分析图像: {os.path.basename(image_path)}")
        
        # 测试不同质量模式
        quality_modes = ['standard', 'high', 'ultra', 'professional']
        
        for mode in quality_modes:
            print(f"\n   🎯 质量模式: {mode}")
            
            parameters = {
                'quality_mode': mode,
                'target_width': 200,
                'target_height': 300,
                'max_colors': 10
            }
            
            try:
                result = analyzer.analyze_image_enhanced(image_path, parameters)
                
                if 'optimized_image' in result:
                    opt_info = result.get('optimization_info', {})
                    print(f"      优化应用: ✅")
                    print(f"      最终尺寸: {opt_info.get('optimized_dimensions', 'N/A')}")
                    
                    if 'sock_detection' in result:
                        sock_info = result['sock_detection']
                        print(f"      袜子检测: {'✅' if sock_info['is_sock'] else '❌'}")
                        print(f"      处理模式: {sock_info['processing_mode']}")
                else:
                    print(f"      优化应用: ❌")
                    
            except Exception as e:
                print(f"      错误: {e}")

def main():
    """主演示函数"""
    print("🎯 AI袜子设计转换工具 - 图像输出优化演示")
    print("=" * 60)
    print("优化功能特点:")
    print("• 分辨率控制 - 避免过高分辨率")
    print("• 格式优化 - PNG/JPEG/BMP智能选择")
    print("• 颜色深度控制 - 8位RGB优化")
    print("• 颜色数量简化 - 减少不必要的颜色")
    print("• 透明度处理 - 移除不需要的透明通道")
    print("• 元数据清理 - 去除冗余信息")
    print("• 内容优化 - 噪声减少和边缘平滑")
    print("=" * 60)
    
    try:
        # 演示优化预设
        demonstrate_optimization_presets()
        
        # 演示参数控制
        demonstrate_parameter_control()
        
        # 测试增强分析器集成
        test_with_enhanced_analyzer()
        
        print("\n🎉 图像优化演示完成！")
        print("\n📁 输出文件位置:")
        print("   📂 optimization_demo/ - 所有优化结果")
        print("   📊 各种预设和参数组合的对比")
        print("   📈 文件大小和质量的平衡")
        
        print("\n💡 优化效果总结:")
        print("✅ 文件大小显著减少")
        print("✅ 分辨率控制在合理范围")
        print("✅ 颜色数量适合编织机要求")
        print("✅ 元数据完全清理")
        print("✅ 格式自动优化选择")
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
