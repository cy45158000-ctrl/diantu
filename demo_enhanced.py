#!/usr/bin/env python3
"""
增强功能演示脚本
演示新的高质量图案生成功能
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from image_processor.enhanced_analyzer import EnhancedImageAnalyzer
from pattern_generator.high_quality_generator import HighQualityPatternGenerator
from pattern_generator.pattern_visualizer import PatternVisualizer

def create_demo_images():
    """创建演示用的测试图像"""
    print("创建演示图像...")
    
    # 创建一个复杂的测试图案
    width, height = 200, 200
    
    # 图案1: 几何图案
    img1 = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img1)
    
    # 绘制复杂几何图案
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
    
    # 绘制同心圆
    for i in range(5):
        radius = 80 - i * 15
        color = colors[i % len(colors)]
        draw.ellipse([width//2 - radius, height//2 - radius, 
                     width//2 + radius, height//2 + radius], 
                    fill=color)
    
    # 添加星形图案
    for i in range(8):
        angle = i * 45
        x1 = width//2 + 30 * np.cos(np.radians(angle))
        y1 = height//2 + 30 * np.sin(np.radians(angle))
        x2 = width//2 + 50 * np.cos(np.radians(angle))
        y2 = height//2 + 50 * np.sin(np.radians(angle))
        draw.line([x1, y1, x2, y2], fill='#2C3E50', width=3)
    
    img1.save('demo_geometric.png')
    
    # 图案2: 有机图案
    img2 = Image.new('RGB', (width, height), '#F0F8FF')
    draw2 = ImageDraw.Draw(img2)
    
    # 绘制花朵图案
    np.random.seed(42)
    for _ in range(20):
        x = np.random.randint(20, width-20)
        y = np.random.randint(20, height-20)
        size = np.random.randint(10, 30)
        color = colors[np.random.randint(0, len(colors))]
        
        # 绘制花瓣
        for petal in range(6):
            angle = petal * 60
            px = x + size * np.cos(np.radians(angle)) * 0.7
            py = y + size * np.sin(np.radians(angle)) * 0.7
            draw2.ellipse([px-5, py-5, px+5, py+5], fill=color)
        
        # 花心
        draw2.ellipse([x-3, y-3, x+3, y+3], fill='#FFD700')
    
    img2.save('demo_organic.png')
    
    return ['demo_geometric.png', 'demo_organic.png']

def demonstrate_quality_modes():
    """演示不同质量模式的效果"""
    print("\n" + "="*60)
    print("增强图案生成功能演示")
    print("="*60)
    
    # 创建演示图像
    demo_images = create_demo_images()
    
    # 初始化处理器
    enhanced_analyzer = EnhancedImageAnalyzer()
    hq_generator = HighQualityPatternGenerator()
    visualizer = PatternVisualizer()
    
    for img_path in demo_images:
        print(f"\n处理图像: {img_path}")
        print("-" * 40)
        
        # 测试不同质量模式
        quality_modes = ['standard', 'high', 'ultra']
        
        for quality in quality_modes:
            print(f"\n正在处理 {quality} 质量模式...")
            
            try:
                # 设置参数
                parameters = {
                    'max_colors': 8,
                    'pattern_width': 120,
                    'pattern_height': 120,
                    'quality_level': quality,
                    'preserve_gradients': True,
                    'organic_spacing': quality in ['high', 'ultra'],
                    'detail_enhancement': quality == 'ultra'
                }
                
                # 增强分析
                analysis_result = enhanced_analyzer.analyze_image_enhanced(img_path, parameters)
                
                # 生成高质量模式
                pattern_result = hq_generator.generate_high_quality_pattern(
                    analysis_result, parameters
                )
                
                # 显示统计信息
                stats = pattern_result['statistics']
                quality_assessment = pattern_result['quality_assessment']
                difficulty = pattern_result['knitting_difficulty']
                
                print(f"  质量等级: {quality_assessment['quality_grade']}")
                print(f"  整体质量评分: {quality_assessment['overall_quality_score']:.2f}")
                print(f"  总针数: {stats['total_stitches']}")
                print(f"  颜色数量: {len(pattern_result['color_mapping'])}")
                print(f"  编织难度: {difficulty['difficulty_level']}")
                print(f"  预估时间: {stats['estimated_total_time_hours']} 小时")
                
                # 生成可视化预览
                if quality == 'ultra':  # 只为ultra模式生成详细预览
                    print("  生成详细预览...")
                    previews = visualizer.create_high_quality_preview(
                        pattern_result, 'detailed'
                    )
                    
                    # 创建HTML预览
                    html_content = visualizer.create_pattern_preview_html(pattern_result)
                    preview_filename = f"preview_{img_path.replace('.png', '')}_{quality}.html"
                    with open(preview_filename, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                    print(f"  预览已保存: {preview_filename}")
                
            except Exception as e:
                print(f"  错误: {str(e)}")
                continue
    
    print("\n" + "="*60)
    print("演示完成！")
    print("生成的文件:")
    for img in demo_images:
        print(f"  - {img}")
    
    html_files = [f for f in os.listdir('.') if f.startswith('preview_') and f.endswith('.html')]
    for html_file in html_files:
        print(f"  - {html_file}")
    
    print("\n打开HTML文件查看详细的高质量预览效果")

def compare_quality_modes():
    """比较不同质量模式的性能和效果"""
    print("\n质量模式对比分析")
    print("-" * 30)
    
    test_image = 'demo_geometric.png'
    if not os.path.exists(test_image):
        create_demo_images()
    
    enhanced_analyzer = EnhancedImageAnalyzer()
    hq_generator = HighQualityPatternGenerator()
    
    results = {}
    
    for quality in ['standard', 'high', 'ultra']:
        print(f"\n测试 {quality} 模式...")
        
        import time
        start_time = time.time()
        
        parameters = {
            'max_colors': 8,
            'pattern_width': 100,
            'pattern_height': 100,
            'quality_level': quality,
            'preserve_gradients': True,
            'organic_spacing': quality in ['high', 'ultra'],
            'detail_enhancement': quality == 'ultra'
        }
        
        try:
            analysis_result = enhanced_analyzer.analyze_image_enhanced(test_image, parameters)
            pattern_result = hq_generator.generate_high_quality_pattern(analysis_result, parameters)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            results[quality] = {
                'processing_time': processing_time,
                'quality_score': pattern_result['quality_assessment']['overall_quality_score'],
                'complexity': pattern_result['pattern_complexity']['overall_complexity'],
                'difficulty': pattern_result['knitting_difficulty']['difficulty_score']
            }
            
            print(f"  处理时间: {processing_time:.2f} 秒")
            print(f"  质量评分: {results[quality]['quality_score']:.2f}")
            print(f"  复杂度: {results[quality]['complexity']:.2f}")
            print(f"  难度评分: {results[quality]['difficulty']:.2f}")
            
        except Exception as e:
            print(f"  处理失败: {str(e)}")
    
    # 生成对比表格
    print("\n" + "="*70)
    print("质量模式对比总结")
    print("="*70)
    print(f"{'模式':<10} {'时间(秒)':<10} {'质量评分':<10} {'复杂度':<10} {'难度评分':<10}")
    print("-"*70)
    
    for quality, data in results.items():
        print(f"{quality:<10} {data['processing_time']:<10.2f} "
              f"{data['quality_score']:<10.2f} {data['complexity']:<10.2f} "
              f"{data['difficulty']:<10.2f}")

def main():
    """主函数"""
    print("🧶 AI编织图案生成器 - 增强功能演示")
    print("=" * 50)
    
    try:
        # 创建必要的目录
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('output', exist_ok=True)
        
        # 运行演示
        demonstrate_quality_modes()
        
        # 运行对比分析
        compare_quality_modes()
        
        print("\n🎉 演示完成！查看生成的HTML文件了解详细效果。")
        
    except KeyboardInterrupt:
        print("\n\n用户中断了演示。")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
