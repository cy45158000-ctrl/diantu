#!/usr/bin/env python
"""
AI袜子设计转换工具 - 示例脚本
演示如何使用核心功能
"""

import sys
import os
import numpy as np
from PIL import Image

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from image_processor.analyzer import ImageAnalyzer
from pattern_generator.generator import PatternGenerator
from file_converter.converter import FileConverter

def create_sample_image(output_path='sample_sock_design.png'):
    """创建一个示例袜子设计图案"""
    width, height = 120, 120
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # 背景色 (白色)
    image[:, :] = [255, 255, 255]
    
    # 添加一些彩色图案
    # 红色圆形
    center_x, center_y = 30, 30
    for y in range(height):
        for x in range(width):
            if (x - center_x)**2 + (y - center_y)**2 <= 15**2:
                image[y, x] = [255, 0, 0]
    
    # 绿色矩形
    image[60:80, 20:50] = [0, 255, 0]
    
    # 蓝色条纹
    for i in range(0, width, 10):
        image[90:110, i:i+5] = [0, 0, 255]
    
    # 黄色小点
    for y in range(20, 100, 15):
        for x in range(70, 110, 15):
            image[y:y+3, x:x+3] = [255, 255, 0]
    
    # 保存图像
    pil_image = Image.fromarray(image)
    pil_image.save(output_path)
    print(f"示例图案已保存到: {output_path}")
    
    return output_path

def demonstrate_conversion():
    """演示完整的转换流程"""
    print("=" * 60)
    print("AI袜子设计转换工具 - 演示")
    print("=" * 60)
    
    # 1. 创建示例图像
    print("\n1. 创建示例袜子设计图案...")
    sample_image_path = create_sample_image()
    
    # 2. 初始化处理器
    print("\n2. 初始化处理器...")
    analyzer = ImageAnalyzer()
    generator = PatternGenerator()
    converter = FileConverter()
    
    # 3. 分析图像
    print("\n3. 分析图像...")
    parameters = {
        'max_colors': 6,
        'target_width': 80,
        'target_height': 80
    }
    
    try:
        analysis_result = analyzer.analyze_image(sample_image_path, parameters)
        print(f"   - 原始尺寸: {analysis_result['original_dimensions']}")
        print(f"   - 目标尺寸: {analysis_result['target_dimensions']}")
        print(f"   - 检测到 {analysis_result['color_analysis']['total_colors']} 种颜色")
        print(f"   - 检测到 {analysis_result['shape_analysis']['total_shapes']} 个形状")
        print(f"   - 对称性得分: {analysis_result['layout_analysis']['symmetry_score']:.3f}")
        print(f"   - 复杂度得分: {analysis_result['layout_analysis']['complexity_score']:.3f}")
    except Exception as e:
        print(f"   错误: {e}")
        return
    
    # 4. 生成编织模式
    print("\n4. 生成编织模式...")
    pattern_parameters = {
        'pattern_width': 80,
        'pattern_height': 80,
        'max_colors': 6,
        'stitch_type': 'knit'
    }
    
    try:
        pattern_result = generator.generate_pattern(analysis_result, pattern_parameters)
        stats = pattern_result['statistics']
        print(f"   - 总针数: {stats['total_stitches']}")
        print(f"   - 总行数: {stats['total_rows']}")
        print(f"   - 每行针数: {stats['stitches_per_row']}")
        print(f"   - 复杂度评分: {stats['complexity_score']:.3f}")
        print(f"   - 预估编织时间: {stats['estimated_time_minutes']} 分钟")
        print(f"   - 使用颜色数: {len(pattern_result['color_mapping'])}")
    except Exception as e:
        print(f"   错误: {e}")
        return
    
    # 5. 保存预览图像
    print("\n5. 保存预览图像...")
    try:
        preview_path = 'pattern_preview.png'
        generator.save_preview(pattern_result, preview_path)
        print(f"   - 预览图像已保存到: {preview_path}")
    except Exception as e:
        print(f"   错误: {e}")
    
    # 6. 转换为各种格式
    print("\n6. 转换为各种格式...")
    formats_to_test = ['json', 'csv', 'txt', 'bmp']
    
    conversion_parameters = {
        'pattern_name': '示例袜子图案',
        'export_date': '2024-01-01',
        'scale_factor': 5,
        'add_grid': True
    }
    
    for format_type in formats_to_test:
        try:
            output_path = f'sample_pattern.{format_type}'
            success = converter.convert(
                pattern_result, 
                output_path, 
                format_type, 
                conversion_parameters
            )
            if success:
                print(f"   ✓ {format_type.upper()} 格式已保存到: {output_path}")
            else:
                print(f"   ✗ {format_type.upper()} 格式转换失败")
        except Exception as e:
            print(f"   ✗ {format_type.upper()} 格式转换错误: {e}")
    
    # 7. 显示颜色信息
    print("\n7. 颜色信息:")
    for color_id, color_info in pattern_result['color_mapping'].items():
        print(f"   - {color_info['name']}: {color_info['hex']} "
              f"(占比: {color_info['proportion']:.1%})")
    
    # 8. 显示编织说明示例
    print("\n8. 编织说明示例 (前5行):")
    row_instructions = pattern_result['row_instructions']
    for i, instruction in enumerate(row_instructions[:5]):
        print(f"   {instruction}")
    if len(row_instructions) > 5:
        print(f"   ... 还有 {len(row_instructions) - 5} 行")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("生成的文件:")
    files = [
        'sample_sock_design.png',
        'pattern_preview.png',
        'sample_pattern.json',
        'sample_pattern.csv',
        'sample_pattern.txt',
        'sample_pattern.bmp'
    ]
    for file in files:
        if os.path.exists(file):
            print(f"  - {file}")
    print("=" * 60)

if __name__ == '__main__':
    demonstrate_conversion()
