import unittest
import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from image_processor.analyzer import ImageAnalyzer
from pattern_generator.generator import PatternGenerator
from file_converter.converter import FileConverter
import numpy as np
from PIL import Image

class TestImageAnalyzer(unittest.TestCase):
    """图像分析器测试"""
    
    def setUp(self):
        self.analyzer = ImageAnalyzer()
        
        # 创建测试图像
        test_image = np.random.randint(0, 255, (50, 50, 3), dtype=np.uint8)
        self.test_image_path = 'test_image.png'
        Image.fromarray(test_image).save(self.test_image_path)
    
    def tearDown(self):
        # 清理测试文件
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)
    
    def test_analyze_image(self):
        """测试图像分析功能"""
        parameters = {
            'max_colors': 5,
            'target_width': 30,
            'target_height': 30
        }
        
        result = self.analyzer.analyze_image(self.test_image_path, parameters)
        
        self.assertIn('color_analysis', result)
        self.assertIn('shape_analysis', result)
        self.assertIn('layout_analysis', result)
        self.assertIn('resized_image', result)
        
        # 检查调整后图像尺寸
        resized_image = result['resized_image']
        self.assertEqual(resized_image.shape[:2], (30, 30))

class TestPatternGenerator(unittest.TestCase):
    """模式生成器测试"""
    
    def setUp(self):
        self.generator = PatternGenerator()
        
        # 创建模拟分析结果
        self.analysis_result = {
            'resized_image': np.random.randint(0, 255, (20, 20, 3), dtype=np.uint8),
            'color_analysis': {
                'palette': [
                    {'id': 0, 'rgb': [255, 0, 0], 'hex': '#ff0000', 'proportion': 0.6},
                    {'id': 1, 'rgb': [0, 255, 0], 'hex': '#00ff00', 'proportion': 0.4}
                ]
            }
        }
    
    def test_generate_pattern(self):
        """测试模式生成功能"""
        parameters = {
            'pattern_width': 20,
            'pattern_height': 20,
            'max_colors': 2,
            'stitch_type': 'knit'
        }
        
        result = self.generator.generate_pattern(self.analysis_result, parameters)
        
        self.assertIn('dot_matrix', result)
        self.assertIn('knitting_instructions', result)
        self.assertIn('color_mapping', result)
        self.assertIn('statistics', result)
        
        # 检查点阵尺寸
        dot_matrix = result['dot_matrix']
        self.assertEqual(dot_matrix.shape, (20, 20))

class TestFileConverter(unittest.TestCase):
    """文件转换器测试"""
    
    def setUp(self):
        self.converter = FileConverter()
        
        # 创建模拟模式结果
        self.pattern_result = {
            'dot_matrix': np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]),
            'color_mapping': {
                0: {'rgb': [255, 0, 0], 'hex': '#ff0000', 'name': '红色', 'proportion': 0.5},
                1: {'rgb': [0, 255, 0], 'hex': '#00ff00', 'name': '绿色', 'proportion': 0.5}
            },
            'knitting_instructions': [],
            'row_instructions': ['第1行: 红色 1针, 绿色 1针, 红色 1针'],
            'statistics': {
                'total_stitches': 9,
                'total_rows': 3,
                'stitches_per_row': 3,
                'complexity_score': 0.5,
                'estimated_time_minutes': 5
            },
            'dimensions': {'width': 3, 'height': 3}
        }
    
    def test_convert_to_json(self):
        """测试JSON格式转换"""
        output_path = 'test_output.json'
        
        success = self.converter.convert(
            self.pattern_result, 
            output_path, 
            'json'
        )
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # 清理
        if os.path.exists(output_path):
            os.remove(output_path)
    
    def test_convert_to_csv(self):
        """测试CSV格式转换"""
        output_path = 'test_output.csv'
        
        success = self.converter.convert(
            self.pattern_result, 
            output_path, 
            'csv'
        )
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))
        
        # 清理
        if os.path.exists(output_path):
            os.remove(output_path)

if __name__ == '__main__':
    unittest.main()
