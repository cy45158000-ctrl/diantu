#!/usr/bin/env python3
"""
测试透明背景袜子图案处理功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from PIL import Image, ImageDraw
from src.image_processor.sock_pattern_processor_v2 import SockPatternProcessorV2

def create_test_sock_with_pattern():
    """创建一个带图案的测试袜子图像（模拟您上传的图像）"""
    width, height = 400, 600
    
    # 创建带网格背景的图像
    img = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # 1. 绘制网格背景
    grid_size = 20
    for i in range(0, width, grid_size):
        draw.line([(i, 0), (i, height)], fill='lightgray', width=1)
    for i in range(0, height, grid_size):
        draw.line([(0, i), (width, i)], fill='lightgray', width=1)
    
    # 2. 绘制袜子轮廓（脚踝袜形状）
    # 脚部区域
    foot_left = width // 4
    foot_right = 3 * width // 4
    foot_top = height // 2
    foot_bottom = height - height // 6
    
    # 袜子主体颜色
    sock_color = (173, 216, 230)  # 浅蓝色
    
    # 绘制脚部
    draw.ellipse([foot_left, foot_top, foot_right, foot_bottom], fill=sock_color, outline='darkblue', width=2)
    
    # 脚踝部分
    ankle_left = foot_left + 50
    ankle_right = foot_right - 50
    ankle_top = height // 4
    ankle_bottom = foot_top + 20
    
    draw.rectangle([ankle_left, ankle_top, ankle_right, ankle_bottom], fill=sock_color, outline='darkblue', width=2)
    
    # 3. 添加图案
    # 花朵图案
    pattern_color = (255, 165, 0)  # 橙色
    for i in range(3):
        for j in range(4):
            x = foot_left + 60 + j * 40
            y = foot_top + 40 + i * 50
            
            # 绘制简单的花朵
            draw.ellipse([x-8, y-8, x+8, y+8], fill=pattern_color)  # 花心
            
            # 花瓣
            for angle in [0, 45, 90, 135, 180, 225, 270, 315]:
                dx = int(15 * np.cos(np.radians(angle)))
                dy = int(15 * np.sin(np.radians(angle)))
                draw.ellipse([x+dx-4, y+dy-4, x+dx+4, y+dy+4], fill=(255, 255, 0))  # 黄色花瓣
    
    # 条纹图案
    stripe_color = (255, 20, 147)  # 深粉色
    for i in range(ankle_top, ankle_bottom, 15):
        draw.rectangle([ankle_left + 10, i, ankle_right - 10, i + 5], fill=stripe_color)
    
    return img

def test_transparent_pattern_extraction():
    """测试透明背景图案提取"""
    print("🧪 测试透明背景袜子图案处理...")
    
    # 1. 创建测试图像
    test_sock = create_test_sock_with_pattern()
    test_sock.save('test_sock_pattern.png')
    print("✅ 测试袜子图像已创建: test_sock_pattern.png")
    
    # 2. 初始化处理器
    processor = SockPatternProcessorV2()
    
    # 3. 处理参数
    parameters = {
        'transparent_background': True,
        'pattern_only': True,
        'complete_pattern': True,
        'generate_symmetry': False
    }
    
    # 4. 处理图像
    try:
        result = processor.process_sock_image('test_sock_pattern.png', parameters)
        
        print("\n📊 处理结果:")
        print(f"✅ 图案提取: {result['pattern_extracted']}")
        print(f"✅ 背景移除: {result['background_removed']}")
        print(f"✅ 图案补全: {result['pattern_completed']}")
        
        # 5. 保存结果
        if 'final_pattern' in result:
            final_pattern = result['final_pattern']
            
            # 转换为PIL图像并保存
            if isinstance(final_pattern, np.ndarray):
                if final_pattern.shape[2] == 4:  # RGBA
                    pil_image = Image.fromarray(final_pattern, 'RGBA')
                    pil_image.save('extracted_pattern_transparent.png')
                    print("✅ 透明背景图案已保存: extracted_pattern_transparent.png")
                else:  # RGB
                    pil_image = Image.fromarray(final_pattern, 'RGB')
                    pil_image.save('extracted_pattern_rgb.png')
                    print("✅ RGB图案已保存: extracted_pattern_rgb.png")
        
        # 6. 保存中间步骤（用于调试）
        if 'background_mask' in result:
            bg_mask = result['background_mask']
            Image.fromarray(bg_mask).save('debug_background_mask.png')
            print("🔍 背景掩码已保存: debug_background_mask.png")
        
        if 'sock_mask' in result:
            sock_mask = result['sock_mask']
            Image.fromarray(sock_mask).save('debug_sock_mask.png')
            print("🔍 袜子掩码已保存: debug_sock_mask.png")
        
        print("\n🎉 透明背景图案提取测试完成!")
        print("📁 输出文件:")
        print("   - extracted_pattern_transparent.png (最终透明背景图案)")
        print("   - debug_background_mask.png (背景检测结果)")
        print("   - debug_sock_mask.png (袜子区域检测)")
        
    except Exception as e:
        print(f"❌ 处理失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 清理测试文件
    # os.remove('test_sock_pattern.png')

if __name__ == "__main__":
    test_transparent_pattern_extraction()
