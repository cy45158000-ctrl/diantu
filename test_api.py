#!/usr/bin/env python
"""
测试API端点的简单脚本
"""

import requests
import json
import os
from PIL import Image
import numpy as np

def test_upload_and_analyze():
    """测试上传和分析功能"""
    print("测试AI袜子设计转换工具API...")
    
    # 创建一个简单的测试图像
    test_image = np.zeros((100, 100, 3), dtype=np.uint8)
    test_image[:50, :50] = [255, 0, 0]  # 红色块
    test_image[50:, 50:] = [0, 255, 0]  # 绿色块
    test_image[:50, 50:] = [0, 0, 255]  # 蓝色块
    
    # 保存测试图像
    pil_image = Image.fromarray(test_image)
    test_image_path = 'test_image.png'
    pil_image.save(test_image_path)
    
    try:
        # 测试上传
        print("\n1. 测试文件上传...")
        with open(test_image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post('http://localhost:5000/upload', files=files)
        
        if response.status_code == 200:
            upload_result = response.json()
            print(f"✓ 上传成功: {upload_result}")
            file_id = upload_result['file_id']
            
            # 测试分析
            print("\n2. 测试图像分析...")
            analyze_data = {
                'file_id': file_id,
                'parameters': {
                    'max_colors': 4,
                    'target_width': 50,
                    'target_height': 50,
                    'stitch_type': 'knit'
                }
            }
            
            response = requests.post(
                'http://localhost:5000/analyze',
                json=analyze_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                analyze_result = response.json()
                print("✓ 分析成功!")
                print(f"  - 检测到颜色数: {len(analyze_result['analysis']['color_analysis']['palette'])}")
                print(f"  - 图案尺寸: {analyze_result['pattern']['dimensions']}")
                print(f"  - 总针数: {analyze_result['pattern']['statistics']['total_stitches']}")
            else:
                print(f"✗ 分析失败: {response.status_code}")
                print(f"错误信息: {response.text}")
        else:
            print(f"✗ 上传失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到服务器，请确保Flask应用正在运行")
    except Exception as e:
        print(f"✗ 测试出错: {e}")
    
    finally:
        # 清理测试文件
        if os.path.exists(test_image_path):
            os.remove(test_image_path)

if __name__ == '__main__':
    test_upload_and_analyze()
