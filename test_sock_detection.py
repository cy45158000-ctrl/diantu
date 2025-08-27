#!/usr/bin/env python3
"""
袜子检测功能测试脚本
测试智能袜子形状检测和图案提取功能
"""

import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
import json
import numpy as np

def convert_for_json(obj):
    """转换数据为JSON兼容格式"""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_for_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_for_json(item) for item in obj]
    elif isinstance(obj, tuple):
        return list(convert_for_json(item) for item in obj)
    else:
        return obj

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.sock_detector import SockShapeDetector
from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer

def create_test_images():
    """创建测试图像"""
    test_dir = "test_images"
    os.makedirs(test_dir, exist_ok=True)
    
    # 创建袜子形状图像
    sock_img = Image.new('RGB', (300, 400), 'white')
    draw = ImageDraw.Draw(sock_img)
    
    # 绘制袜子轮廓
    # 脚部
    draw.ellipse([50, 300, 250, 380], fill='lightblue', outline='darkblue', width=3)
    # 脚踝部分
    draw.rectangle([100, 200, 200, 300], fill='lightblue', outline='darkblue', width=3)
    # 腿部
    draw.rectangle([110, 50, 190, 200], fill='lightblue', outline='darkblue', width=3)
    
    # 添加一些图案
    draw.ellipse([120, 100, 180, 150], fill='red', outline='darkred', width=2)
    draw.rectangle([130, 160, 170, 180], fill='yellow', outline='orange', width=2)
    
    sock_path = os.path.join(test_dir, "test_sock.png")
    sock_img.save(sock_path)
    
    # 创建非袜子图像（风景）
    landscape_img = Image.new('RGB', (300, 400), 'skyblue')
    draw = ImageDraw.Draw(landscape_img)
    
    # 绘制山脉
    draw.polygon([(0, 300), (100, 200), (200, 250), (300, 180), (300, 400), (0, 400)], 
                fill='darkgreen')
    # 绘制太阳
    draw.ellipse([200, 50, 280, 130], fill='yellow', outline='orange', width=3)
    # 绘制云朵
    draw.ellipse([50, 80, 150, 120], fill='white', outline='lightgray', width=2)
    
    landscape_path = os.path.join(test_dir, "test_landscape.png")
    landscape_img.save(landscape_path)
    
    # 创建几何图案
    pattern_img = Image.new('RGB', (300, 400), 'white')
    draw = ImageDraw.Draw(pattern_img)
    
    # 绘制几何图案
    for i in range(0, 300, 50):
        for j in range(0, 400, 50):
            color = ['red', 'blue', 'green', 'yellow', 'purple'][(i//50 + j//50) % 5]
            draw.rectangle([i, j, i+40, j+40], fill=color, outline='black', width=2)
    
    pattern_path = os.path.join(test_dir, "test_pattern.png")
    pattern_img.save(pattern_path)
    
    return [sock_path, landscape_path, pattern_path]

def test_sock_detector():
    """测试袜子检测器"""
    print("🔍 测试袜子检测器...")
    
    # 创建测试图像
    test_images = create_test_images()
    
    # 初始化检测器
    detector = SockShapeDetector()
    
    results = []
    
    for image_path in test_images:
        print(f"\n📸 测试图像: {os.path.basename(image_path)}")
        
        try:
            # 执行检测
            result = detector.detect_sock_shape(image_path)
            
            print(f"  是否为袜子: {result['is_sock']}")
            print(f"  置信度: {result['confidence']:.3f}")
            print(f"  检测方法: {result['detection_method']}")
            
            if result['is_sock'] and result.get('sock_region'):
                sock_region = result['sock_region']
                bbox = sock_region.get('bbox', (0, 0, 0, 0))
                print(f"  袜子区域: x={bbox[0]}, y={bbox[1]}, w={bbox[2]}, h={bbox[3]}")
            
            results.append({
                'image': os.path.basename(image_path),
                'result': result
            })
            
        except Exception as e:
            print(f"  ❌ 检测失败: {e}")
            results.append({
                'image': os.path.basename(image_path),
                'error': str(e)
            })
    
    return results

def test_enhanced_analyzer():
    """测试增强分析器的袜子检测集成"""
    print("\n🚀 测试增强分析器集成...")
    
    # 创建测试图像
    test_images = create_test_images()
    
    # 初始化分析器
    analyzer = EnhancedImageAnalyzer()
    
    results = []
    
    for image_path in test_images:
        print(f"\n📊 分析图像: {os.path.basename(image_path)}")
        
        try:
            # 分析参数
            parameters = {
                'max_colors': 8,
                'target_width': 100,
                'target_height': 100,
                'quality_mode': 'high',
                'preserve_details': True,
                'organic_style': True
            }
            
            # 执行分析
            result = analyzer.analyze_image_enhanced(image_path, parameters)
            
            # 检查袜子检测结果
            if 'sock_detection' in result:
                sock_info = result['sock_detection']
                print(f"  袜子检测: {sock_info['is_sock']}")
                print(f"  处理模式: {sock_info['processing_mode']}")
                print(f"  置信度: {sock_info['confidence']:.3f}")
                print(f"  检测方法: {sock_info['detection_method']}")
            else:
                print("  ⚠️ 没有袜子检测信息")
            
            # 检查基本分析结果
            print(f"  颜色数量: {len(result['color_analysis']['palette'])}")
            print(f"  图像尺寸: {result['target_dimensions']}")
            
            results.append({
                'image': os.path.basename(image_path),
                'sock_detection': result.get('sock_detection', {}),
                'success': True
            })
            
        except Exception as e:
            print(f"  ❌ 分析失败: {e}")
            results.append({
                'image': os.path.basename(image_path),
                'error': str(e),
                'success': False
            })
    
    return results

def visualize_results(detector_results, analyzer_results):
    """可视化测试结果"""
    print("\n📈 生成测试报告...")
    
    # 创建报告
    report = {
        'test_summary': {
            'total_images': len(detector_results),
            'sock_detected': sum(1 for r in detector_results if r.get('result', {}).get('is_sock', False)),
            'successful_analysis': sum(1 for r in analyzer_results if r.get('success', False))
        },
        'detector_results': detector_results,
        'analyzer_results': analyzer_results
    }
    
    # 保存报告
    serializable_report = convert_for_json(report)
    with open('sock_detection_test_report.json', 'w', encoding='utf-8') as f:
        json.dump(serializable_report, f, ensure_ascii=False, indent=2)
    
    print("✅ 测试报告已保存到 sock_detection_test_report.json")
    
    # 打印总结
    print(f"\n📋 测试总结:")
    print(f"  总测试图像: {report['test_summary']['total_images']}")
    print(f"  检测到袜子: {report['test_summary']['sock_detected']}")
    print(f"  成功分析: {report['test_summary']['successful_analysis']}")

def main():
    """主测试函数"""
    print("🧦 AI袜子设计转换工具 - 袜子检测功能测试")
    print("=" * 50)
    
    try:
        # 测试袜子检测器
        detector_results = test_sock_detector()
        
        # 测试增强分析器集成
        analyzer_results = test_enhanced_analyzer()
        
        # 生成可视化报告
        visualize_results(detector_results, analyzer_results)
        
        print("\n🎉 所有测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
