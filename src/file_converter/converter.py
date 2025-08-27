import numpy as np
from PIL import Image
import struct
import csv
import json
import os
from typing import Dict, List, Any, BinaryIO

class FileConverter:
    """文件转换器，将编织模式转换为各种机器格式"""
    
    def __init__(self):
        self.supported_formats = ['bmp', 'pas', 'dat', 'csv', 'json', 'txt']
    
    def convert(self, pattern_result: Dict[str, Any], output_path: str, 
                format_type: str, parameters: Dict[str, Any] = None) -> bool:
        """
        转换模式到指定格式
        
        Args:
            pattern_result: 模式生成结果
            output_path: 输出文件路径
            format_type: 输出格式类型
            parameters: 转换参数
        
        Returns:
            转换是否成功
        """
        if parameters is None:
            parameters = {}
        
        try:
            if format_type.lower() == 'bmp':
                return self._convert_to_bmp(pattern_result, output_path, parameters)
            elif format_type.lower() == 'pas':
                return self._convert_to_pas(pattern_result, output_path, parameters)
            elif format_type.lower() == 'dat':
                return self._convert_to_dat(pattern_result, output_path, parameters)
            elif format_type.lower() == 'csv':
                return self._convert_to_csv(pattern_result, output_path, parameters)
            elif format_type.lower() == 'json':
                return self._convert_to_json(pattern_result, output_path, parameters)
            elif format_type.lower() == 'txt':
                return self._convert_to_txt(pattern_result, output_path, parameters)
            else:
                raise ValueError(f"不支持的格式: {format_type}")
        
        except Exception as e:
            print(f"转换失败: {str(e)}")
            return False
    
    def _convert_to_bmp(self, pattern_result: Dict[str, Any], output_path: str, 
                       parameters: Dict[str, Any]) -> bool:
        """转换为BMP图像格式"""
        dot_matrix = pattern_result['dot_matrix']
        color_mapping = pattern_result['color_mapping']
        
        # 获取参数
        scale_factor = parameters.get('scale_factor', 10)  # 放大倍数
        add_grid = parameters.get('add_grid', True)        # 是否添加网格线
        
        height, width = dot_matrix.shape
        
        # 创建彩色图像
        if add_grid:
            # 考虑网格线的额外像素
            img_height = height * scale_factor + (height + 1)
            img_width = width * scale_factor + (width + 1)
            image = np.full((img_height, img_width, 3), 128, dtype=np.uint8)  # 灰色背景作为网格
            
            # 填充每个格子
            for row in range(height):
                for col in range(width):
                    color_id = dot_matrix[row, col]
                    if color_id in color_mapping:
                        color = color_mapping[color_id]['rgb']
                        
                        # 计算在放大图像中的位置
                        start_row = row * (scale_factor + 1) + 1
                        end_row = start_row + scale_factor
                        start_col = col * (scale_factor + 1) + 1
                        end_col = start_col + scale_factor
                        
                        image[start_row:end_row, start_col:end_col] = color
        else:
            # 简单放大，无网格
            img_height = height * scale_factor
            img_width = width * scale_factor
            image = np.zeros((img_height, img_width, 3), dtype=np.uint8)
            
            for row in range(height):
                for col in range(width):
                    color_id = dot_matrix[row, col]
                    if color_id in color_mapping:
                        color = color_mapping[color_id]['rgb']
                        
                        start_row = row * scale_factor
                        end_row = start_row + scale_factor
                        start_col = col * scale_factor
                        end_col = start_col + scale_factor
                        
                        image[start_row:end_row, start_col:end_col] = color
        
        # 保存BMP文件（使用标准方法）
        pil_image = Image.fromarray(image)
        
        # 应用基本优化
        # 移除元数据并优化保存
        clean_image = Image.new(pil_image.mode, pil_image.size)
        clean_image.putdata(list(pil_image.getdata()))
        
        clean_image.save(output_path, format='BMP', optimize=True)
        
        print(f"💾 BMP保存完成: {os.path.getsize(output_path) / 1024:.1f} KB")
        
        return True
    
    def _convert_to_pas(self, pattern_result: Dict[str, Any], output_path: str, 
                       parameters: Dict[str, Any]) -> bool:
        """转换为PAS格式（编织机专用格式）"""
        dot_matrix = pattern_result['dot_matrix']
        color_mapping = pattern_result['color_mapping']
        knitting_instructions = pattern_result['knitting_instructions']
        
        # PAS格式头部信息
        header = {
            'version': '1.0',
            'pattern_name': parameters.get('pattern_name', 'sock_pattern'),
            'width': dot_matrix.shape[1],
            'height': dot_matrix.shape[0],
            'colors': len(color_mapping),
            'created_by': 'AI Sock Design Converter'
        }
        
        with open(output_path, 'wb') as f:
            # 写入头部 (自定义PAS格式)
            f.write(b'PAS1')  # 文件标识
            f.write(struct.pack('<I', header['width']))    # 宽度
            f.write(struct.pack('<I', header['height']))   # 高度
            f.write(struct.pack('<I', header['colors']))   # 颜色数
            
            # 写入颜色调色板
            for i in range(max(color_mapping.keys()) + 1):
                if i in color_mapping:
                    rgb = color_mapping[i]['rgb']
                    f.write(struct.pack('<BBB', rgb[0], rgb[1], rgb[2]))
                else:
                    f.write(struct.pack('<BBB', 0, 0, 0))  # 黑色默认
            
            # 写入模式数据 (每个像素一个字节表示颜色索引)
            for row in range(dot_matrix.shape[0]):
                for col in range(dot_matrix.shape[1]):
                    color_id = dot_matrix[row, col]
                    f.write(struct.pack('<B', color_id))
            
            # 写入编织指令
            instruction_data = json.dumps(knitting_instructions).encode('utf-8')
            f.write(struct.pack('<I', len(instruction_data)))  # 指令数据长度
            f.write(instruction_data)
        
        return True
    
    def _convert_to_dat(self, pattern_result: Dict[str, Any], output_path: str, 
                       parameters: Dict[str, Any]) -> bool:
        """转换为DAT格式（通用数据格式）"""
        dot_matrix = pattern_result['dot_matrix']
        
        # DAT格式：简单的二进制矩阵数据
        with open(output_path, 'wb') as f:
            # 写入尺寸信息
            height, width = dot_matrix.shape
            f.write(struct.pack('<II', width, height))
            
            # 写入矩阵数据
            dot_matrix.astype(np.uint8).tobytes()
            f.write(dot_matrix.astype(np.uint8).tobytes())
        
        return True
    
    def _convert_to_csv(self, pattern_result: Dict[str, Any], output_path: str, 
                       parameters: Dict[str, Any]) -> bool:
        """转换为CSV格式"""
        dot_matrix = pattern_result['dot_matrix']
        color_mapping = pattern_result['color_mapping']
        
        include_colors = parameters.get('include_colors', True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # 写入头部信息
            writer.writerow(['AI Sock Design Pattern'])
            writer.writerow(['Width', dot_matrix.shape[1]])
            writer.writerow(['Height', dot_matrix.shape[0]])
            writer.writerow([])  # 空行
            
            # 写入颜色映射
            if include_colors:
                writer.writerow(['Color Mapping:'])
                writer.writerow(['Color ID', 'RGB', 'Hex', 'Name', 'Proportion'])
                for color_id, color_info in color_mapping.items():
                    writer.writerow([
                        color_id,
                        f"({color_info['rgb'][0]},{color_info['rgb'][1]},{color_info['rgb'][2]})",
                        color_info['hex'],
                        color_info['name'],
                        f"{color_info['proportion']:.3f}"
                    ])
                writer.writerow([])  # 空行
            
            # 写入模式数据
            writer.writerow(['Pattern Data:'])
            for row in dot_matrix:
                writer.writerow(row.tolist())
        
        return True
    
    def _convert_to_json(self, pattern_result: Dict[str, Any], output_path: str, 
                        parameters: Dict[str, Any]) -> bool:
        """转换为JSON格式"""
        # 创建可序列化的数据
        export_data = {
            'metadata': {
                'format_version': '1.0',
                'created_by': 'AI Sock Design Converter',
                'export_date': parameters.get('export_date', ''),
                'pattern_name': parameters.get('pattern_name', 'sock_pattern')
            },
            'dimensions': pattern_result['dimensions'],
            'color_mapping': pattern_result['color_mapping'],
            'pattern_matrix': pattern_result['dot_matrix'].tolist(),
            'statistics': pattern_result['statistics'],
            'knitting_instructions': pattern_result['knitting_instructions'],
            'row_instructions': pattern_result['row_instructions']
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return True
    
    def _convert_to_txt(self, pattern_result: Dict[str, Any], output_path: str, 
                       parameters: Dict[str, Any]) -> bool:
        """转换为文本格式（人类可读的编织说明）"""
        color_mapping = pattern_result['color_mapping']
        row_instructions = pattern_result['row_instructions']
        statistics = pattern_result['statistics']
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("袜子编织模式说明\n")
            f.write("=" * 50 + "\n\n")
            
            # 基本信息
            f.write("基本信息:\n")
            f.write(f"总针数: {statistics['total_stitches']}\n")
            f.write(f"总行数: {statistics['total_rows']}\n")
            f.write(f"每行针数: {statistics['stitches_per_row']}\n")
            f.write(f"复杂度评分: {statistics['complexity_score']:.2f}\n")
            f.write(f"预估编织时间: {statistics['estimated_time_minutes']} 分钟\n\n")
            
            # 颜色信息
            f.write("颜色说明:\n")
            for color_id, color_info in color_mapping.items():
                f.write(f"{color_info['name']}: {color_info['hex']} ")
                f.write(f"(占比: {color_info['proportion']:.1%})\n")
            f.write("\n")
            
            # 逐行编织说明
            f.write("编织说明:\n")
            f.write("-" * 30 + "\n")
            for instruction in row_instructions:
                f.write(f"{instruction}\n")
            
            f.write("\n" + "=" * 50 + "\n")
            f.write("注意事项:\n")
            f.write("1. 请根据实际纱线粗细调整针数\n")
            f.write("2. 建议先织样片确认尺寸\n")
            f.write("3. 颜色变换时注意处理线头\n")
            f.write("4. 建议使用环形针编织\n")
        
        return True
    
    def create_machine_config(self, pattern_result: Dict[str, Any], machine_type: str, 
                            output_path: str) -> bool:
        """创建特定编织机的配置文件"""
        if machine_type.lower() == 'brother':
            return self._create_brother_config(pattern_result, output_path)
        elif machine_type.lower() == 'silver_reed':
            return self._create_silver_reed_config(pattern_result, output_path)
        else:
            # 通用配置
            return self._create_generic_config(pattern_result, output_path)
    
    def _create_brother_config(self, pattern_result: Dict[str, Any], output_path: str) -> bool:
        """创建Brother编织机配置"""
        # Brother机器特定的配置格式
        config = {
            'machine_type': 'Brother',
            'pattern_data': pattern_result['dot_matrix'].tolist(),
            'color_count': len(pattern_result['color_mapping']),
            'stitch_settings': {
                'tension': 5,
                'carriage_speed': 'medium'
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        return True
    
    def _create_silver_reed_config(self, pattern_result: Dict[str, Any], output_path: str) -> bool:
        """创建Silver Reed编织机配置"""
        # Silver Reed机器特定的配置格式
        config = {
            'machine_type': 'Silver Reed',
            'pattern_data': pattern_result['dot_matrix'].tolist(),
            'yarn_carriers': len(pattern_result['color_mapping']),
            'machine_settings': {
                'gauge': 'standard',
                'yarn_tension': 'auto'
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        return True
    
    def _create_generic_config(self, pattern_result: Dict[str, Any], output_path: str) -> bool:
        """创建通用编织机配置"""
        config = {
            'machine_type': 'Generic',
            'pattern_matrix': pattern_result['dot_matrix'].tolist(),
            'color_mapping': pattern_result['color_mapping'],
            'instructions': pattern_result['knitting_instructions'],
            'settings': {
                'recommended_gauge': 'medium',
                'yarn_weight': 'DK/Light Worsted'
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        return True
