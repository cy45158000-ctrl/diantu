#!/usr/bin/env python3
"""
测试Web服务器API的脚本
"""

import requests
import json
import os
from PIL import Image
import io
import base64

def create_test_image():
    """创建一个测试图像"""
    img = Image.new('RGB', (100, 100), 'blue')
    # 添加一些图案
    for i in range(0, 100, 10):
        for j in range(0, 100, 10):
            if (i + j) % 20 == 0:
                img.putpixel((i, j), (255, 0, 0))  # 红色点
    return img

def test_upload_and_analyze():
    """测试上传和分析功能"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 测试Web API...")
    
    # 1. 创建测试图像
    test_img = create_test_image()
    
    # 保存为临时文件
    img_buffer = io.BytesIO()
    test_img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # 2. 测试上传
    print("📤 测试文件上传...")
    try:
        files = {'file': ('test.png', img_buffer, 'image/png')}
        upload_response = requests.post(f"{base_url}/upload", files=files)
        
        if upload_response.status_code == 200:
            upload_data = upload_response.json()
            print(f"✅ 上传成功: {upload_data['file_id']}")
            file_id = upload_data['file_id']
        else:
            print(f"❌ 上传失败: {upload_response.status_code} - {upload_response.text}")
            return
            
    except Exception as e:
        print(f"❌ 上传请求失败: {e}")
        return
    
    # 3. 测试分析
    print("🔍 测试图像分析...")
    try:
        analyze_data = {
            'file_id': file_id,
            'parameters': {
                'max_colors': 8,
                'target_width': 50,
                'target_height': 50,
                'quality_mode': 'high',
                'optimization_preset': 'web_optimized'
            }
        }
        
        analyze_response = requests.post(
            f"{base_url}/analyze",
            json=analyze_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if analyze_response.status_code == 200:
            analyze_result = analyze_response.json()
            print("✅ 分析成功!")
            
            # 显示结果摘要
            if analyze_result.get('success'):
                print("📊 分析结果摘要:")
                
                # 袜子检测
                if 'sock_detection' in analyze_result:
                    sock = analyze_result['sock_detection']
                    print(f"   🧦 袜子检测: {sock.get('is_sock', False)} (置信度: {sock.get('confidence', 0):.1%})")
                
                # 优化信息
                if 'optimization_info' in analyze_result.get('analysis', {}):
                    opt = analyze_result['analysis']['optimization_info']
                    print(f"   📈 优化结果: {opt.get('output_format', 'N/A')} - {opt.get('file_size', 'N/A')}")
                    
                print("✅ 所有测试通过!")
            else:
                print(f"❌ 分析返回失败: {analyze_result}")
                
        else:
            print(f"❌ 分析失败: {analyze_response.status_code}")
            print(f"响应内容: {analyze_response.text}")
            
    except Exception as e:
        print(f"❌ 分析请求失败: {e}")

def test_server_status():
    """测试服务器状态"""
    try:
        response = requests.get("http://127.0.0.1:5000/", timeout=5)
        if response.status_code == 200:
            print("✅ 服务器运行正常")
            return True
        else:
            print(f"❌ 服务器响应异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 无法连接到服务器: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("    Web API 测试工具")
    print("=" * 50)
    
    # 测试服务器状态
    if test_server_status():
        # 执行API测试
        test_upload_and_analyze()
    
    print("=" * 50)
