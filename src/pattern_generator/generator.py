import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2
from typing import Dict, List, Tuple, Any
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from sklearn.cluster import KMeans

class PatternGenerator:
    """模式生成器，将图像分析结果转换为编织模式"""
    
    def __init__(self):
        self.stitch_types = {
            'knit': 0,        # 下针
            'purl': 1,        # 上针
            'slip': 2,        # 滑针
            'decrease': 3,    # 减针
            'increase': 4,    # 加针
            'yarn_over': 5    # 空针
        }
    
    def generate_pattern(self, analysis_result: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据图像分析结果生成编织模式
        
        Args:
            analysis_result: 图像分析结果
            parameters: 生成参数
        
        Returns:
            生成的模式数据
        """
        # 获取参数
        pattern_width = parameters.get('pattern_width', 100)
        pattern_height = parameters.get('pattern_height', 100)
        color_reduction = parameters.get('color_reduction', True)
        max_colors = parameters.get('max_colors', 6)
        stitch_type = parameters.get('stitch_type', 'knit')
        
        # 获取调整后的图像
        resized_image = analysis_result['resized_image']
        color_palette = analysis_result['color_analysis']['palette']
        
        # 生成点阵模式
        dot_matrix = self._create_dot_matrix(resized_image, color_palette, max_colors)
        
        # 生成编织指令
        knitting_instructions = self._generate_knitting_instructions(
            dot_matrix, color_palette, stitch_type
        )
        
        # 生成色彩映射
        color_mapping = self._create_color_mapping(color_palette, max_colors)
        
        # 计算统计信息
        statistics = self._calculate_pattern_statistics(dot_matrix, color_mapping)
        
        return {
            'dot_matrix': dot_matrix,
            'knitting_instructions': knitting_instructions,
            'color_mapping': color_mapping,
            'dimensions': {'width': pattern_width, 'height': pattern_height},
            'statistics': statistics,
            'stitch_count': self._calculate_stitch_count(dot_matrix),
            'row_instructions': self._generate_row_instructions(dot_matrix, color_mapping)
        }
    
    def _create_dot_matrix(self, image: np.ndarray, color_palette: List[Dict], max_colors: int) -> np.ndarray:
        """创建点阵模式"""
        height, width = image.shape[:2]
        
        # 限制颜色数量
        if len(color_palette) > max_colors:
            # 选择最主要的颜色
            main_colors = color_palette[:max_colors]
        else:
            main_colors = color_palette
        
        # 创建颜色映射矩阵
        color_centers = np.array([color['rgb'] for color in main_colors])
        
        # 将图像像素映射到最近的颜色
        image_flat = image.reshape(-1, 3)
        
        # 使用KMeans重新聚类到指定颜色数
        if len(main_colors) > 1:
            kmeans = KMeans(n_clusters=len(main_colors), init=color_centers, n_init=1, random_state=42)
            labels = kmeans.fit_predict(image_flat)
        else:
            labels = np.zeros(len(image_flat), dtype=int)
        
        # 重塑为原图像尺寸
        dot_matrix = labels.reshape(height, width)
        
        return dot_matrix
    
    def _generate_knitting_instructions(self, dot_matrix: np.ndarray, 
                                      color_palette: List[Dict], 
                                      stitch_type: str) -> List[Dict]:
        """生成编织指令"""
        instructions = []
        height, width = dot_matrix.shape
        
        for row in range(height):
            row_data = dot_matrix[row]
            row_instructions = []
            
            # 分析每行的颜色变化
            current_color = row_data[0]
            stitch_count = 1
            
            for col in range(1, width):
                if row_data[col] == current_color:
                    stitch_count += 1
                else:
                    # 颜色变化，记录指令
                    row_instructions.append({
                        'color_id': int(current_color),
                        'stitch_type': stitch_type,
                        'count': stitch_count,
                        'position': col - stitch_count
                    })
                    current_color = row_data[col]
                    stitch_count = 1
            
            # 添加最后一段
            row_instructions.append({
                'color_id': int(current_color),
                'stitch_type': stitch_type,
                'count': stitch_count,
                'position': width - stitch_count
            })
            
            instructions.append({
                'row': row,
                'instructions': row_instructions,
                'total_stitches': width
            })
        
        return instructions
    
    def _create_color_mapping(self, color_palette: List[Dict], max_colors: int) -> Dict[int, Dict]:
        """创建颜色映射"""
        color_mapping = {}
        
        for i, color in enumerate(color_palette[:max_colors]):
            color_mapping[i] = {
                'rgb': color['rgb'],
                'hex': color['hex'],
                'name': f"颜色{i+1}",
                'yarn_weight': self._estimate_yarn_weight(color['proportion']),
                'proportion': color['proportion']
            }
        
        return color_mapping
    
    def _estimate_yarn_weight(self, proportion: float) -> str:
        """根据颜色比例估算纱线用量"""
        if proportion > 0.4:
            return "主色纱 (多)"
        elif proportion > 0.2:
            return "辅色纱 (中)"
        elif proportion > 0.1:
            return "装饰纱 (少)"
        else:
            return "点缀纱 (很少)"
    
    def _calculate_pattern_statistics(self, dot_matrix: np.ndarray, color_mapping: Dict) -> Dict[str, Any]:
        """计算模式统计信息"""
        height, width = dot_matrix.shape
        total_stitches = height * width
        
        # 计算每种颜色的针数
        unique_colors, counts = np.unique(dot_matrix, return_counts=True)
        color_distribution = {}
        
        for color_id, count in zip(unique_colors, counts):
            if color_id in color_mapping:
                color_distribution[int(color_id)] = {
                    'count': int(count),
                    'percentage': float(count / total_stitches * 100),
                    'estimated_rows': int(count / width) if width > 0 else 0
                }
        
        # 计算复杂度
        complexity = self._calculate_pattern_complexity(dot_matrix)
        
        return {
            'total_stitches': total_stitches,
            'total_rows': height,
            'stitches_per_row': width,
            'color_distribution': color_distribution,
            'complexity_score': complexity,
            'estimated_time_minutes': self._estimate_knitting_time(total_stitches, complexity)
        }
    
    def _calculate_pattern_complexity(self, dot_matrix: np.ndarray) -> float:
        """计算模式复杂度"""
        # 计算颜色变化次数
        height, width = dot_matrix.shape
        color_changes = 0
        
        # 水平颜色变化
        for row in range(height):
            for col in range(width - 1):
                if dot_matrix[row, col] != dot_matrix[row, col + 1]:
                    color_changes += 1
        
        # 垂直颜色变化
        for col in range(width):
            for row in range(height - 1):
                if dot_matrix[row, col] != dot_matrix[row + 1, col]:
                    color_changes += 1
        
        # 标准化复杂度得分
        max_changes = 2 * height * width - height - width
        complexity = color_changes / max_changes if max_changes > 0 else 0
        
        return float(complexity)
    
    def _estimate_knitting_time(self, total_stitches: int, complexity: float) -> int:
        """估算编织时间（分钟）"""
        # 基础时间：每针约0.5秒
        base_time_seconds = total_stitches * 0.5
        
        # 复杂度调整：复杂模式需要更多时间
        complexity_multiplier = 1 + complexity * 2
        
        total_time_seconds = base_time_seconds * complexity_multiplier
        return int(total_time_seconds / 60)  # 转换为分钟
    
    def _calculate_stitch_count(self, dot_matrix: np.ndarray) -> Dict[str, int]:
        """计算针法统计"""
        height, width = dot_matrix.shape
        return {
            'total_stitches': height * width,
            'rows': height,
            'stitches_per_row': width,
            'pattern_repeats': self._find_pattern_repeats(dot_matrix)
        }
    
    def _find_pattern_repeats(self, dot_matrix: np.ndarray) -> int:
        """查找模式重复次数"""
        height, width = dot_matrix.shape
        
        # 简单的重复检测：检查行的重复
        unique_rows = []
        for row in range(height):
            row_data = tuple(dot_matrix[row])
            if row_data not in unique_rows:
                unique_rows.append(row_data)
        
        return len(unique_rows)
    
    def _generate_row_instructions(self, dot_matrix: np.ndarray, color_mapping: Dict) -> List[str]:
        """生成逐行编织说明"""
        instructions = []
        height, width = dot_matrix.shape
        
        for row in range(height):
            row_data = dot_matrix[row]
            instruction = f"第{row + 1}行: "
            
            current_color = row_data[0]
            count = 1
            
            for col in range(1, width):
                if row_data[col] == current_color:
                    count += 1
                else:
                    color_name = color_mapping.get(current_color, {}).get('name', f'颜色{current_color}')
                    instruction += f"{color_name} {count}针, "
                    current_color = row_data[col]
                    count = 1
            
            # 添加最后一段
            color_name = color_mapping.get(current_color, {}).get('name', f'颜色{current_color}')
            instruction += f"{color_name} {count}针"
            
            instructions.append(instruction)
        
        return instructions
    
    def save_preview(self, pattern_result: Dict[str, Any], output_path: str) -> None:
        """保存模式预览图像"""
        dot_matrix = pattern_result['dot_matrix']
        color_mapping = pattern_result['color_mapping']
        
        # 创建彩色预览图像
        height, width = dot_matrix.shape
        preview_image = np.zeros((height, width, 3), dtype=np.uint8)
        
        for color_id, color_info in color_mapping.items():
            mask = dot_matrix == color_id
            preview_image[mask] = color_info['rgb']
        
        # 放大图像以便查看
        scale_factor = max(1, 500 // max(height, width))
        preview_image = np.repeat(np.repeat(preview_image, scale_factor, axis=0), scale_factor, axis=1)
        
        # 保存图像
        pil_image = Image.fromarray(preview_image)
        pil_image.save(output_path)
    
    def create_pattern_chart(self, pattern_result: Dict[str, Any], output_path: str) -> None:
        """创建编织图表"""
        dot_matrix = pattern_result['dot_matrix']
        color_mapping = pattern_result['color_mapping']
        
        # 创建matplotlib图表
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # 显示点阵模式
        height, width = dot_matrix.shape
        
        # 创建颜色映射
        colors = []
        for i in range(len(color_mapping)):
            if i in color_mapping:
                rgb = [c/255.0 for c in color_mapping[i]['rgb']]
                colors.append(rgb)
            else:
                colors.append([0, 0, 0])  # 黑色作为默认
        
        # 绘制网格
        for row in range(height):
            for col in range(width):
                color_id = dot_matrix[row, col]
                if color_id < len(colors):
                    rect = patches.Rectangle((col, height - row - 1), 1, 1, 
                                           facecolor=colors[color_id], 
                                           edgecolor='gray', linewidth=0.5)
                    ax.add_patch(rect)
        
        # 设置图表属性
        ax.set_xlim(0, width)
        ax.set_ylim(0, height)
        ax.set_aspect('equal')
        ax.set_title('编织模式图表')
        ax.set_xlabel('针数')
        ax.set_ylabel('行数')
        
        # 添加颜色图例
        legend_elements = []
        for color_id, color_info in color_mapping.items():
            rgb = [c/255.0 for c in color_info['rgb']]
            legend_elements.append(patches.Patch(color=rgb, label=color_info['name']))
        
        ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1, 1))
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
