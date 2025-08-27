#!/usr/bin/env python
"""
创建一个简单的测试图像
"""
import numpy as np
from PIL import Image

def create_test_sock_pattern():
    """创建一个简单的袜子图案用于测试"""
    # 创建60x60的图像
    width, height = 60, 60
    image = np.zeros((height, width, 3), dtype=np.uint8)
    
    # 白色背景
    image[:, :] = [255, 255, 255]
    
    # 红色心形图案（简化版）
    center_x, center_y = 30, 25
    
    # 绘制心形的上半部分（两个圆）
    for y in range(height):
        for x in range(width):
            # 左圆
            if (x - 22)**2 + (y - 20)**2 <= 8**2:
                image[y, x] = [255, 100, 100]  # 浅红色
            # 右圆  
            if (x - 38)**2 + (y - 20)**2 <= 8**2:
                image[y, x] = [255, 100, 100]  # 浅红色
            # 下三角形
            if y > 25 and abs(x - 30) < (45 - y) and y < 42:
                image[y, x] = [255, 50, 50]   # 深红色
    
    # 添加一些装饰点
    for i in range(5, 55, 10):
        for j in range(5, 55, 10):
            if i != 30 or j != 30:  # 避免覆盖心形
                image[j-1:j+2, i-1:i+2] = [100, 100, 255]  # 蓝色小点
    
    # 保存图像
    pil_image = Image.fromarray(image)
    pil_image.save('test_sock_pattern.png')
    print("测试袜子图案已保存为: test_sock_pattern.png")
    print("图案尺寸: 60x60 像素")
    print("包含: 白色背景 + 红色心形 + 蓝色装饰点")

if __name__ == '__main__':
    create_test_sock_pattern()
