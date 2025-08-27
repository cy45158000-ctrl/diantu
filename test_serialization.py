#!/usr/bin/env python
"""
测试NumPy序列化转换
"""
import sys
import os
import json
import numpy as np

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def convert_numpy_to_json(obj):
    """递归转换NumPy数组为普通Python类型以便JSON序列化"""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_numpy_to_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_to_json(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(convert_numpy_to_json(item) for item in obj)
    else:
        return obj

def test_serialization():
    """测试序列化函数"""
    print("测试NumPy序列化转换...")
    
    # 创建测试数据
    test_data = {
        'array': np.array([[1, 2, 3], [4, 5, 6]]),
        'int': np.int32(42),
        'float': np.float64(3.14),
        'list': [np.array([1, 2]), np.int64(100)],
        'nested': {
            'sub_array': np.array([7, 8, 9]),
            'normal_data': 'hello'
        }
    }
    
    print("原始数据类型:")
    print(f"  array: {type(test_data['array'])}")
    print(f"  int: {type(test_data['int'])}")
    print(f"  float: {type(test_data['float'])}")
    
    # 转换数据
    converted = convert_numpy_to_json(test_data)
    
    print("\n转换后数据类型:")
    print(f"  array: {type(converted['array'])}")
    print(f"  int: {type(converted['int'])}")
    print(f"  float: {type(converted['float'])}")
    
    # 测试JSON序列化
    try:
        json_str = json.dumps(converted, indent=2)
        print("\n✓ JSON序列化成功!")
        print("序列化结果:")
        print(json_str[:200] + "..." if len(json_str) > 200 else json_str)
        return True
    except Exception as e:
        print(f"\n✗ JSON序列化失败: {e}")
        return False

if __name__ == '__main__':
    success = test_serialization()
    if success:
        print("\n🎉 序列化测试通过!")
    else:
        print("\n❌ 序列化测试失败!")
