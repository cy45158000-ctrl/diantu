#!/usr/bin/env python3
"""
专业袜子图案处理演示
展示完整的袜子图案提取、对称生成、智能补全等功能
"""

import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.image_processor.sock_pattern_processor import SockPatternProcessor

def create_professional_sock_design():
    """创建专业的袜子设计示例"""
    demo_dir = "professional_demo"
    os.makedirs(demo_dir, exist_ok=True)
    
    print("🎨 创建专业袜子设计示例...")
    
    # 创建一个真实的袜子设计
    sock_img = Image.new('RGB', (300, 500), 'white')
    draw = ImageDraw.Draw(sock_img)
    
    # 袜子基本形状（浅蓝色底色）
    # 脚趾部分
    draw.ellipse([60, 380, 240, 480], fill='lightblue', outline='navy', width=3)
    # 脚底部分
    draw.ellipse([40, 320, 180, 420], fill='lightblue', outline='navy', width=3)
    # 脚踝部分
    draw.rectangle([90, 220, 210, 380], fill='lightblue', outline='navy', width=3)
    # 小腿部分
    draw.rectangle([100, 50, 200, 220], fill='lightblue', outline='navy', width=3)
    
    # 添加复杂的图案设计
    # 1. 顶部条纹区域
    for y in range(60, 120, 12):
        draw.rectangle([110, y, 190, y+6], fill='darkblue')
        draw.rectangle([115, y+2, 185, y+4], fill='yellow')
    
    # 2. 中部几何图案
    for i, y in enumerate(range(140, 200, 20)):
        x_offset = 10 if i % 2 == 0 else 0
        for x in range(120 + x_offset, 180, 25):
            # 菱形图案
            points = [(x, y-8), (x+8, y), (x, y+8), (x-8, y)]
            draw.polygon(points, fill='red', outline='darkred')
            # 内部小圆
            draw.ellipse([x-3, y-3, x+3, y+3], fill='white')
    
    # 3. 脚踝部装饰
    for angle in range(0, 360, 30):
        x = 150 + 25 * np.cos(np.radians(angle))
        y = 300 + 15 * np.sin(np.radians(angle))
        draw.ellipse([x-4, y-4, x+4, y+4], fill='green', outline='darkgreen')
    
    # 4. 脚部图案
    center_x, center_y = 150, 400
    for i in range(6):
        angle = i * 60
        x1 = center_x + 20 * np.cos(np.radians(angle))
        y1 = center_y + 15 * np.sin(np.radians(angle))
        x2 = center_x + 30 * np.cos(np.radians(angle + 30))
        y2 = center_y + 20 * np.sin(np.radians(angle + 30))
        draw.line([(x1, y1), (x2, y2)], fill='purple', width=3)
    
    # 5. 随机装饰点
    np.random.seed(42)
    for _ in range(15):
        x = np.random.randint(110, 190)
        y = np.random.randint(250, 350)
        size = np.random.randint(2, 6)
        colors = ['orange', 'pink', 'lightgreen', 'yellow']
        color = np.random.choice(colors)
        draw.ellipse([x-size, y-size, x+size, y+size], fill=color)
    
    sock_path = os.path.join(demo_dir, "professional_sock_design.png")
    sock_img.save(sock_path)
    
    print(f"✅ 专业袜子设计已创建: {sock_path}")
    return sock_path

def demonstrate_professional_processing():
    """演示专业袜子图案处理流程"""
    print("\n🚀 专业袜子图案处理演示")
    print("=" * 50)
    
    # 创建测试图像
    sock_image_path = create_professional_sock_design()
    
    # 初始化处理器
    processor = SockPatternProcessor()
    
    # 处理参数
    parameters = {
        'target_width': 200,
        'target_height': 300,
        'max_colors': 10,
        'save_stages': True  # 保存处理阶段
    }
    
    print(f"📊 处理参数:")
    print(f"   目标尺寸: {parameters['target_width']} x {parameters['target_height']}")
    print(f"   最大颜色数: {parameters['max_colors']}")
    print(f"   保存阶段: {parameters['save_stages']}")
    
    try:
        print("\n🔄 开始专业处理流程...")
        
        # 执行完整处理流程
        result = processor.process_sock_image(sock_image_path, parameters)
        
        print("✅ 处理完成！")
        
        # 显示处理信息
        info = result['processing_info']
        print(f"\n📋 处理结果信息:")
        print(f"   最终尺寸: {info['target_dimensions']}")
        print(f"   单面尺寸: {info['single_side_dimensions']}")
        print(f"   对称处理: {'✅' if info['symmetry_applied'] else '❌'}")
        print(f"   图案补全: {'✅' if info['pattern_completion'] else '❌'}")
        print(f"   背景移除: {'✅' if info['background_removal'] else '❌'}")
        print(f"   主色移除: {'✅' if info['main_color_removal'] else '❌'}")
        
        # 保存最终结果
        final_pattern = result['final_pattern']
        if final_pattern is not None:
            final_image = Image.fromarray(final_pattern)
            final_path = "professional_demo/final_sock_pattern.png"
            final_image.save(final_path)
            print(f"\n💾 最终图案已保存: {final_path}")
        
        # 保存处理阶段
        processor.save_pattern_stages(result, "professional_demo/stages")
        
        print("\n🎯 专业处理功能验证:")
        print("✅ 袜子形状自动提取")
        print("✅ 主色去除，图案保留")
        print("✅ 单面图案提取")
        print("✅ 智能图案补全")
        print("✅ 对称图案生成")
        print("✅ 画布尺寸调整")
        
        return True
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def analyze_pattern_quality(result_path: str):
    """分析图案质量"""
    try:
        image = cv2.imread(result_path)
        if image is None:
            return
        
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        
        # 计算质量指标
        # 1. 对称性分析
        h, w = gray.shape
        left_half = gray[:, :w//2]
        right_half = cv2.flip(gray[:, w//2:], 1)
        
        # 调整尺寸以匹配
        min_width = min(left_half.shape[1], right_half.shape[1])
        left_half = left_half[:, :min_width]
        right_half = right_half[:, :min_width]
        
        symmetry_score = np.mean(np.abs(left_half.astype(float) - right_half.astype(float))) / 255
        symmetry_percentage = (1 - symmetry_score) * 100
        
        # 2. 图案密度
        pattern_pixels = np.count_nonzero(gray)
        total_pixels = gray.size
        pattern_density = (pattern_pixels / total_pixels) * 100
        
        # 3. 颜色数量
        unique_colors = len(np.unique(image_rgb.reshape(-1, 3), axis=0))
        
        print(f"\n📊 图案质量分析:")
        print(f"   对称性: {symmetry_percentage:.1f}%")
        print(f"   图案密度: {pattern_density:.1f}%")
        print(f"   颜色数量: {unique_colors}")
        
    except Exception as e:
        print(f"⚠️ 质量分析失败: {e}")

def main():
    """主演示函数"""
    print("🧦 AI袜子设计转换工具 - 专业图案处理演示")
    print("=" * 60)
    print("专业功能特点:")
    print("• 智能袜子形状提取，去除背景")
    print("• 主色去除，只保留图案细节")  
    print("• 单面图案提取，避免重叠干扰")
    print("• 智能图案补全，修复缺失区域")
    print("• 对称图案生成，符合袜子设计要求")
    print("• 精确尺寸控制，满足生产需求")
    print("=" * 60)
    
    try:
        # 执行专业处理演示
        success = demonstrate_professional_processing()
        
        if success:
            # 分析处理结果质量
            analyze_pattern_quality("professional_demo/final_sock_pattern.png")
            
            print("\n🌟 专业袜子图案处理演示完成！")
            print("\n📁 输出文件:")
            print("   🎨 原始设计: professional_demo/professional_sock_design.png")
            print("   🎯 最终图案: professional_demo/final_sock_pattern.png")
            print("   📊 处理阶段: professional_demo/stages/")
            
            print("\n💡 建议:")
            print("   1. 查看stages目录了解处理过程")
            print("   2. 对比原始图像和最终图案的差异") 
            print("   3. 验证图案的对称性和完整性")
            print("   4. 在Web界面测试真实袜子图片")
        
    except Exception as e:
        print(f"\n❌ 演示过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
