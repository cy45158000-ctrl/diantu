import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2
from typing import Dict, List, Tuple, Any
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from sklearn.cluster import KMeans
import scipy.ndimage as ndimage
from scipy import interpolate
import random

class HighQualityPatternGenerator:
    """高质量模式生成器，专注于生成手工风格的编织模式"""
    
    def __init__(self):
        self.stitch_types = {
            'knit': 0,        # 下针
            'purl': 1,        # 上针
            'slip': 2,        # 滑针
            'decrease': 3,    # 减针
            'increase': 4,    # 加针
            'yarn_over': 5    # 空针
        }
        
        # 高质量处理参数
        self.use_anti_aliasing = True
        self.preserve_organic_spacing = True
        self.enhance_detail_transitions = True
        
    def generate_high_quality_pattern(self, analysis_result: Dict[str, Any], 
                                    parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成高质量的手工风格编织模式
        
        Args:
            analysis_result: 增强的图像分析结果
            parameters: 生成参数
        
        Returns:
            高质量的模式数据
        """
        # 获取参数
        pattern_width = parameters.get('pattern_width', 200)  # 提高默认分辨率
        pattern_height = parameters.get('pattern_height', 200)
        color_reduction = parameters.get('color_reduction', True)
        max_colors = parameters.get('max_colors', 8)
        stitch_type = parameters.get('stitch_type', 'knit')
        quality_level = parameters.get('quality_level', 'high')  # low/medium/high/ultra
        preserve_gradients = parameters.get('preserve_gradients', True)
        organic_spacing = parameters.get('organic_spacing', True)
        detail_enhancement = parameters.get('detail_enhancement', True)
        
        # 获取增强的图像数据
        enhanced_image = analysis_result.get('enhanced_image', analysis_result['resized_image'])
        color_analysis = analysis_result['color_analysis']
        
        # 生成高质量点阵模式
        if quality_level == 'ultra':
            dot_matrix = self._create_ultra_quality_matrix(
                enhanced_image, color_analysis, max_colors, preserve_gradients
            )
        elif quality_level == 'high':
            dot_matrix = self._create_high_quality_matrix(
                enhanced_image, color_analysis, max_colors, preserve_gradients
            )
        else:
            dot_matrix = self._create_standard_matrix(
                enhanced_image, color_analysis, max_colors
            )
        
        # 应用有机间距调整
        if organic_spacing:
            dot_matrix = self._apply_organic_spacing(dot_matrix, analysis_result)
        
        # 细节增强处理
        if detail_enhancement:
            dot_matrix = self._enhance_pattern_details(dot_matrix, color_analysis)
        
        # 生成高质量编织指令
        knitting_instructions = self._generate_enhanced_knitting_instructions(
            dot_matrix, color_analysis, stitch_type, organic_spacing
        )
        
        # 创建增强的颜色映射
        enhanced_color_mapping = self._create_enhanced_color_mapping(
            color_analysis, max_colors
        )
        
        # 计算详细统计信息
        enhanced_statistics = self._calculate_enhanced_statistics(
            dot_matrix, enhanced_color_mapping, analysis_result
        )
        
        # 生成质量评估
        quality_assessment = self._assess_pattern_quality(
            dot_matrix, enhanced_color_mapping, analysis_result
        )
        
        return {
            'dot_matrix': dot_matrix,
            'knitting_instructions': knitting_instructions,
            'color_mapping': enhanced_color_mapping,
            'dimensions': {'width': pattern_width, 'height': pattern_height},
            'statistics': enhanced_statistics,
            'quality_assessment': quality_assessment,
            'stitch_count': self._calculate_detailed_stitch_count(dot_matrix),
            'row_instructions': self._generate_detailed_row_instructions(
                dot_matrix, enhanced_color_mapping, organic_spacing
            ),
            'gradient_transitions': self._analyze_gradient_transitions(dot_matrix),
            'pattern_complexity': self._analyze_pattern_complexity(dot_matrix),
            'knitting_difficulty': self._assess_knitting_difficulty(dot_matrix, knitting_instructions)
        }
    
    def _create_ultra_quality_matrix(self, image: np.ndarray, color_analysis: Dict,
                                   max_colors: int, preserve_gradients: bool) -> np.ndarray:
        """创建超高质量点阵模式"""
        height, width = image.shape[:2]
        
        # 使用更精确的颜色映射
        color_labels = color_analysis['labels']
        
        if preserve_gradients:
            # 应用双线性插值以创建平滑过渡
            dot_matrix = self._apply_gradient_interpolation(color_labels, color_analysis)
        else:
            dot_matrix = color_labels
        
        # 应用细节保留滤波
        dot_matrix = self._apply_detail_preserving_filter(dot_matrix)
        
        # 边缘增强
        dot_matrix = self._enhance_pattern_edges(dot_matrix, image)
        
        return dot_matrix
    
    def _create_high_quality_matrix(self, image: np.ndarray, color_analysis: Dict,
                                  max_colors: int, preserve_gradients: bool) -> np.ndarray:
        """创建高质量点阵模式"""
        height, width = image.shape[:2]
        color_labels = color_analysis['labels']
        
        if preserve_gradients:
            # 使用双三次插值进行颜色过渡
            dot_matrix = self._apply_smooth_transitions(color_labels, color_analysis)
        else:
            dot_matrix = color_labels
        
        # 应用轻微的模糊以减少锯齿效应
        if self.use_anti_aliasing:
            dot_matrix = self._apply_anti_aliasing(dot_matrix)
        
        return dot_matrix
    
    def _create_standard_matrix(self, image: np.ndarray, color_analysis: Dict,
                              max_colors: int) -> np.ndarray:
        """创建标准质量点阵模式"""
        return color_analysis['labels']
    
    def _apply_gradient_interpolation(self, color_labels: np.ndarray, 
                                    color_analysis: Dict) -> np.ndarray:
        """应用渐变插值以创建平滑的颜色过渡"""
        height, width = color_labels.shape
        
        # 创建插值网格
        y_coords, x_coords = np.mgrid[0:height, 0:width]
        
        # 对每种颜色创建权重映射
        enhanced_matrix = np.zeros_like(color_labels, dtype=np.float32)
        
        # 查找颜色边界
        for color_id in range(len(color_analysis['palette'])):
            mask = (color_labels == color_id)
            if np.any(mask):
                # 计算距离变换
                distance = ndimage.distance_transform_edt(~mask)
                
                # 创建权重函数
                weight = np.exp(-distance / 3.0)  # 可调整的衰减参数
                enhanced_matrix += weight * color_id
        
        # 标准化并转换为整数
        enhanced_matrix = np.round(enhanced_matrix).astype(int)
        enhanced_matrix = np.clip(enhanced_matrix, 0, len(color_analysis['palette']) - 1)
        
        return enhanced_matrix
    
    def _apply_smooth_transitions(self, color_labels: np.ndarray,
                                color_analysis: Dict) -> np.ndarray:
        """应用平滑过渡"""
        # 使用中值滤波保持边缘同时平滑区域
        smoothed = ndimage.median_filter(color_labels.astype(np.float32), size=3)
        
        # 保留原始的强边缘
        edges = cv2.Canny(color_labels.astype(np.uint8), 1, 2)
        result = np.where(edges > 0, color_labels, smoothed)
        
        return result.astype(int)
    
    def _apply_detail_preserving_filter(self, dot_matrix: np.ndarray) -> np.ndarray:
        """应用细节保留滤波"""
        # 使用双边滤波保留边缘同时平滑区域
        filtered = cv2.bilateralFilter(
            dot_matrix.astype(np.uint8), 
            d=5, 
            sigmaColor=25, 
            sigmaSpace=25
        )
        return filtered.astype(int)
    
    def _enhance_pattern_edges(self, dot_matrix: np.ndarray, 
                             original_image: np.ndarray) -> np.ndarray:
        """增强图案边缘"""
        # 从原始图像提取边缘信息
        gray = cv2.cvtColor(original_image, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # 在边缘位置保持原始颜色值
        enhanced = dot_matrix.copy()
        edge_pixels = edges > 0
        
        # 在边缘位置增强对比度
        if np.any(edge_pixels):
            enhanced[edge_pixels] = dot_matrix[edge_pixels]  # 保持原始值
        
        return enhanced
    
    def _apply_anti_aliasing(self, dot_matrix: np.ndarray) -> np.ndarray:
        """应用抗锯齿处理"""
        # 轻微模糊以减少锯齿效应
        blurred = ndimage.gaussian_filter(dot_matrix.astype(np.float32), sigma=0.5)
        return np.round(blurred).astype(int)
    
    def _apply_organic_spacing(self, dot_matrix: np.ndarray, 
                             analysis_result: Dict[str, Any]) -> np.ndarray:
        """应用有机间距调整，模拟手工制作的不规则性"""
        if not self.preserve_organic_spacing:
            return dot_matrix
        
        height, width = dot_matrix.shape
        organic_matrix = dot_matrix.copy()
        
        # 添加轻微的随机偏移以模拟手工不规则性
        noise_strength = 0.1  # 控制随机性强度
        
        # 生成平滑的随机偏移场
        random.seed(42)  # 确保可重复性
        offset_x = np.random.normal(0, noise_strength, (height, width))
        offset_y = np.random.normal(0, noise_strength, (height, width))
        
        # 平滑偏移场
        offset_x = ndimage.gaussian_filter(offset_x, sigma=2)
        offset_y = ndimage.gaussian_filter(offset_y, sigma=2)
        
        # 应用偏移（仅在边界和纹理变化区域）
        edges = cv2.Canny(dot_matrix.astype(np.uint8), 1, 2)
        edge_regions = ndimage.binary_dilation(edges, iterations=2)
        
        # 只在边缘区域应用有机变化
        for i in range(height):
            for j in range(width):
                if edge_regions[i, j]:
                    new_i = int(np.clip(i + offset_y[i, j], 0, height-1))
                    new_j = int(np.clip(j + offset_x[i, j], 0, width-1))
                    
                    # 混合原始值和偏移值
                    alpha = 0.3  # 混合强度
                    organic_matrix[i, j] = int(
                        alpha * dot_matrix[new_i, new_j] + 
                        (1 - alpha) * dot_matrix[i, j]
                    )
        
        return organic_matrix
    
    def _enhance_pattern_details(self, dot_matrix: np.ndarray, 
                               color_analysis: Dict) -> np.ndarray:
        """增强图案细节"""
        enhanced = dot_matrix.copy()
        
        # 识别细节区域（高频变化区域）
        grad_x = np.gradient(dot_matrix.astype(float), axis=1)
        grad_y = np.gradient(dot_matrix.astype(float), axis=0)
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # 在高梯度区域增强细节
        detail_threshold = np.percentile(gradient_magnitude, 75)
        detail_regions = gradient_magnitude > detail_threshold
        
        # 在细节区域应用锐化
        kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
        sharpened = cv2.filter2D(dot_matrix.astype(np.float32), -1, kernel)
        
        # 只在细节区域应用锐化效果
        enhanced = np.where(detail_regions, 
                          np.clip(sharpened, 0, len(color_analysis['palette'])-1).astype(int),
                          enhanced)
        
        return enhanced
    
    def _generate_enhanced_knitting_instructions(self, dot_matrix: np.ndarray,
                                               color_analysis: Dict, stitch_type: str,
                                               organic_spacing: bool) -> List[Dict]:
        """生成增强的编织指令"""
        instructions = []
        height, width = dot_matrix.shape
        
        for row in range(height):
            row_data = dot_matrix[row]
            row_instructions = []
            
            # 分析颜色变化并生成更智能的指令
            current_color = row_data[0]
            stitch_count = 1
            
            for col in range(1, width):
                if row_data[col] == current_color:
                    stitch_count += 1
                else:
                    # 颜色变化，记录指令
                    instruction = {
                        'color_id': int(current_color),
                        'stitch_type': stitch_type,
                        'count': stitch_count,
                        'position': col - stitch_count,
                        'transition_type': self._analyze_color_transition(
                            current_color, row_data[col], color_analysis
                        )
                    }
                    
                    # 如果启用有机间距，添加变化建议
                    if organic_spacing:
                        instruction['organic_notes'] = self._suggest_organic_variations(
                            stitch_count, stitch_type
                        )
                    
                    row_instructions.append(instruction)
                    current_color = row_data[col]
                    stitch_count = 1
            
            # 添加最后一段
            final_instruction = {
                'color_id': int(current_color),
                'stitch_type': stitch_type,
                'count': stitch_count,
                'position': width - stitch_count
            }
            
            if organic_spacing:
                final_instruction['organic_notes'] = self._suggest_organic_variations(
                    stitch_count, stitch_type
                )
            
            row_instructions.append(final_instruction)
            
            instructions.append({
                'row': row,
                'instructions': row_instructions,
                'total_stitches': width,
                'complexity_level': self._assess_row_complexity(row_instructions),
                'estimated_time_minutes': self._estimate_row_time(row_instructions)
            })
        
        return instructions
    
    def _analyze_color_transition(self, color1: int, color2: int, 
                                color_analysis: Dict) -> str:
        """分析颜色过渡类型"""
        palette = color_analysis['palette']
        
        if color1 == color2:
            return 'same'
        
        # 查找渐变映射
        gradient_map = color_analysis.get('gradient_mapping', [])
        for gradient in gradient_map:
            if ((gradient['from_color'] == color1 and gradient['to_color'] == color2) or
                (gradient['from_color'] == color2 and gradient['to_color'] == color1)):
                return gradient['transition_quality']
        
        # 计算颜色距离
        if color1 < len(palette) and color2 < len(palette):
            rgb1 = np.array(palette[color1]['rgb'])
            rgb2 = np.array(palette[color2]['rgb'])
            distance = np.linalg.norm(rgb1 - rgb2)
            
            if distance < 50:
                return 'smooth'
            elif distance < 100:
                return 'moderate'
            else:
                return 'sharp'
        
        return 'unknown'
    
    def _suggest_organic_variations(self, stitch_count: int, stitch_type: str) -> List[str]:
        """建议有机变化"""
        suggestions = []
        
        if stitch_count > 10:
            suggestions.append("考虑在长段中添加轻微的张力变化")
        
        if stitch_count > 20:
            suggestions.append("建议分段编织以保持手工感")
        
        if stitch_type == 'knit' and stitch_count > 5:
            suggestions.append("可以适当调整针目大小创造纹理变化")
        
        return suggestions
    
    def _assess_row_complexity(self, row_instructions: List[Dict]) -> str:
        """评估行的复杂度"""
        color_changes = len(row_instructions) - 1
        
        if color_changes == 0:
            return 'simple'
        elif color_changes <= 3:
            return 'moderate'
        elif color_changes <= 6:
            return 'complex'
        else:
            return 'very_complex'
    
    def _estimate_row_time(self, row_instructions: List[Dict]) -> float:
        """估算行编织时间"""
        base_time = 0.5  # 分钟
        
        for instruction in row_instructions:
            stitch_count = instruction['count']
            base_time += stitch_count * 0.02  # 每针0.02分钟
            
            # 颜色变化增加时间
            if 'transition_type' in instruction:
                if instruction['transition_type'] == 'sharp':
                    base_time += 0.5  # 额外时间处理颜色变化
                elif instruction['transition_type'] == 'moderate':
                    base_time += 0.3
        
        return round(base_time, 1)
    
    def _create_enhanced_color_mapping(self, color_analysis: Dict, 
                                     max_colors: int) -> Dict[int, Dict]:
        """创建增强的颜色映射"""
        palette = color_analysis['palette'][:max_colors]
        color_mapping = {}
        
        for i, color in enumerate(palette):
            # 扩展颜色信息
            mapping_entry = {
                'rgb': color['rgb'],
                'hex': color['hex'],
                'name': f"颜色{i+1}",
                'yarn_weight': self._estimate_yarn_weight(color['proportion']),
                'proportion': color['proportion'],
                'luminance': color.get('luminance', 0),
                'saturation': color.get('saturation', 0),
                'color_role': color.get('color_role', '装饰色'),
                'contrast_ratio': self._calculate_contrast_ratio(color, palette),
                'recommended_yarn_type': self._recommend_yarn_type(color),
                'knitting_notes': self._generate_knitting_notes(color)
            }
            
            color_mapping[i] = mapping_entry
        
        return color_mapping
    
    def _estimate_yarn_weight(self, proportion: float) -> str:
        """根据颜色占比估算纱线重量级别"""
        if proportion > 0.4:
            return "主要用量"
        elif proportion > 0.2:
            return "中等用量"
        elif proportion > 0.05:
            return "少量用量"
        else:
            return "装饰用量"
    
    def _calculate_contrast_ratio(self, target_color: Dict, palette: List[Dict]) -> float:
        """计算与其他颜色的对比度"""
        target_rgb = np.array(target_color['rgb'])
        contrasts = []
        
        for other_color in palette:
            if other_color['id'] != target_color['id']:
                other_rgb = np.array(other_color['rgb'])
                
                # 计算相对亮度
                def relative_luminance(rgb):
                    rgb_norm = rgb / 255.0
                    return 0.299 * rgb_norm[0] + 0.587 * rgb_norm[1] + 0.114 * rgb_norm[2]
                
                l1 = relative_luminance(target_rgb)
                l2 = relative_luminance(other_rgb)
                
                # WCAG对比度公式
                if l1 > l2:
                    contrast = (l1 + 0.05) / (l2 + 0.05)
                else:
                    contrast = (l2 + 0.05) / (l1 + 0.05)
                
                contrasts.append(contrast)
        
        return float(np.mean(contrasts)) if contrasts else 1.0
    
    def _recommend_yarn_type(self, color: Dict) -> str:
        """推荐纱线类型"""
        saturation = color.get('saturation', 0)
        luminance = color.get('luminance', 128)
        
        if saturation > 0.7:
            return "高饱和度纱线 (如丝光棉)"
        elif luminance < 64:
            return "深色纱线 (确保染色均匀)"
        elif luminance > 192:
            return "浅色纱线 (注意防污)"
        else:
            return "标准纱线"
    
    def _generate_knitting_notes(self, color: Dict) -> List[str]:
        """生成编织注意事项"""
        notes = []
        
        proportion = color.get('proportion', 0)
        if proportion > 0.4:
            notes.append("主色纱，准备充足用量")
        elif proportion < 0.05:
            notes.append("少量使用，注意线头处理")
        
        saturation = color.get('saturation', 0)
        if saturation > 0.8:
            notes.append("高饱和度颜色，注意褪色保护")
        
        return notes
    
    def _calculate_enhanced_statistics(self, dot_matrix: np.ndarray,
                                     color_mapping: Dict, 
                                     analysis_result: Dict) -> Dict[str, Any]:
        """计算增强的统计信息"""
        height, width = dot_matrix.shape
        total_stitches = height * width
        
        # 计算每种颜色的详细统计
        unique_colors, counts = np.unique(dot_matrix, return_counts=True)
        color_distribution = {}
        
        for color_id, count in zip(unique_colors, counts):
            if color_id in color_mapping:
                color_info = color_mapping[color_id]
                color_distribution[int(color_id)] = {
                    'count': int(count),
                    'percentage': float(count / total_stitches * 100),
                    'estimated_rows': int(count / width) if width > 0 else 0,
                    'yarn_length_meters': self._estimate_yarn_length(count, color_info),
                    'yarn_weight_grams': self._estimate_yarn_weight_grams(count, color_info)
                }
        
        # 计算复杂度指标
        complexity_metrics = self._calculate_complexity_metrics(dot_matrix)
        
        # 计算质量指标
        quality_metrics = analysis_result.get('quality_metrics', {})
        
        return {
            'total_stitches': total_stitches,
            'total_rows': height,
            'stitches_per_row': width,
            'color_distribution': color_distribution,
            'complexity_metrics': complexity_metrics,
            'quality_metrics': quality_metrics,
            'estimated_total_time_hours': self._estimate_total_knitting_time(dot_matrix, complexity_metrics),
            'yarn_requirements': self._calculate_yarn_requirements(color_distribution),
            'difficulty_assessment': self._assess_overall_difficulty(complexity_metrics, color_distribution)
        }
    
    def _estimate_yarn_length(self, stitch_count: int, color_info: Dict) -> float:
        """估算纱线长度（米）"""
        # 假设每针约需要1.2厘米纱线
        length_cm = stitch_count * 1.2
        return round(length_cm / 100, 2)  # 转换为米
    
    def _estimate_yarn_weight_grams(self, stitch_count: int, color_info: Dict) -> float:
        """估算纱线重量（克）"""
        length_meters = self._estimate_yarn_length(stitch_count, color_info)
        # 假设DK重量纱线约每100米22克
        weight_grams = length_meters * 0.22
        return round(weight_grams, 1)
    
    def _calculate_complexity_metrics(self, dot_matrix: np.ndarray) -> Dict[str, float]:
        """计算复杂度指标"""
        # 颜色变化频率
        color_changes_h = np.sum(np.diff(dot_matrix, axis=1) != 0)
        color_changes_v = np.sum(np.diff(dot_matrix, axis=0) != 0)
        total_possible_changes = (dot_matrix.shape[0] * (dot_matrix.shape[1] - 1) + 
                                 dot_matrix.shape[1] * (dot_matrix.shape[0] - 1))
        
        color_change_frequency = (color_changes_h + color_changes_v) / total_possible_changes
        
        # 图案不规则性
        pattern_variance = np.var(dot_matrix.astype(float))
        
        # 细节密度
        edges = cv2.Canny(dot_matrix.astype(np.uint8), 1, 2)
        detail_density = np.sum(edges > 0) / edges.size
        
        return {
            'color_change_frequency': float(color_change_frequency),
            'pattern_variance': float(pattern_variance),
            'detail_density': float(detail_density),
            'overall_complexity': float((color_change_frequency + detail_density) / 2)
        }
    
    def _estimate_total_knitting_time(self, dot_matrix: np.ndarray, 
                                    complexity_metrics: Dict) -> float:
        """估算总编织时间（小时）"""
        total_stitches = dot_matrix.size
        
        # 基础时间：每针0.5秒
        base_time_seconds = total_stitches * 0.5
        
        # 复杂度调整
        complexity_multiplier = 1 + complexity_metrics['overall_complexity'] * 3
        
        # 颜色变化调整
        color_change_multiplier = 1 + complexity_metrics['color_change_frequency'] * 2
        
        total_time_seconds = base_time_seconds * complexity_multiplier * color_change_multiplier
        return round(total_time_seconds / 3600, 1)  # 转换为小时
    
    def _calculate_yarn_requirements(self, color_distribution: Dict) -> Dict[str, Any]:
        """计算纱线需求"""
        total_weight = sum(color['yarn_weight_grams'] for color in color_distribution.values())
        total_length = sum(color['yarn_length_meters'] for color in color_distribution.values())
        
        return {
            'total_weight_grams': round(total_weight, 1),
            'total_length_meters': round(total_length, 2),
            'main_colors': len([c for c in color_distribution.values() if c['percentage'] > 10]),
            'accent_colors': len([c for c in color_distribution.values() if c['percentage'] <= 10]),
            'recommended_yarn_weight': 'DK (Light Worsted)',
            'estimated_cost_range': f"${total_weight * 0.05:.1f} - ${total_weight * 0.15:.1f}"
        }
    
    def _assess_overall_difficulty(self, complexity_metrics: Dict, 
                                 color_distribution: Dict) -> str:
        """评估整体难度"""
        complexity_score = complexity_metrics['overall_complexity']
        color_count = len(color_distribution)
        
        if complexity_score < 0.2 and color_count <= 3:
            return "初学者"
        elif complexity_score < 0.4 and color_count <= 5:
            return "进阶"
        elif complexity_score < 0.6 and color_count <= 8:
            return "中级"
        else:
            return "高级"
    
    def _assess_pattern_quality(self, dot_matrix: np.ndarray, 
                              color_mapping: Dict, analysis_result: Dict) -> Dict[str, Any]:
        """评估图案质量"""
        # 分辨率质量
        resolution_score = min(dot_matrix.size / 10000, 1.0)  # 标准化到10k像素
        
        # 颜色质量
        color_quality = analysis_result.get('color_analysis', {}).get('color_harmony', {}).get('harmony_score', 0.5)
        
        # 细节保留质量
        detail_quality = analysis_result.get('quality_metrics', {}).get('sharpness', 0.5)
        
        # 整体质量评分
        overall_quality = (resolution_score + color_quality + detail_quality) / 3
        
        return {
            'resolution_score': float(resolution_score),
            'color_harmony_score': float(color_quality),
            'detail_preservation_score': float(detail_quality),
            'overall_quality_score': float(overall_quality),
            'quality_grade': self._grade_quality(overall_quality),
            'improvement_suggestions': self._suggest_improvements(overall_quality, dot_matrix)
        }
    
    def _grade_quality(self, score: float) -> str:
        """质量评级"""
        if score >= 0.9:
            return "优秀 (A+)"
        elif score >= 0.8:
            return "很好 (A)"
        elif score >= 0.7:
            return "良好 (B)"
        elif score >= 0.6:
            return "一般 (C)"
        else:
            return "需要改进 (D)"
    
    def _suggest_improvements(self, quality_score: float, dot_matrix: np.ndarray) -> List[str]:
        """建议改进措施"""
        suggestions = []
        
        if quality_score < 0.7:
            suggestions.append("考虑增加图案分辨率以获得更好的细节")
        
        if np.unique(dot_matrix).size > 8:
            suggestions.append("减少颜色数量可能会改善编织可操作性")
        
        complexity = self._calculate_complexity_metrics(dot_matrix)
        if complexity['color_change_frequency'] > 0.5:
            suggestions.append("过于频繁的颜色变化可能增加编织难度")
        
        return suggestions
    
    def _calculate_detailed_stitch_count(self, dot_matrix: np.ndarray) -> Dict[str, int]:
        """计算详细的针数统计"""
        height, width = dot_matrix.shape
        
        # 计算行统计
        row_stats = []
        for row in range(height):
            unique_colors = len(np.unique(dot_matrix[row]))
            color_changes = np.sum(np.diff(dot_matrix[row]) != 0)
            row_stats.append({
                'row': row,
                'colors_used': unique_colors,
                'color_changes': color_changes,
                'complexity': 'high' if color_changes > width * 0.3 else 'low'
            })
        
        return {
            'total_stitches': height * width,
            'rows': height,
            'stitches_per_row': width,
            'pattern_repeats': self._find_detailed_pattern_repeats(dot_matrix),
            'row_statistics': row_stats,
            'most_complex_rows': [r['row'] for r in sorted(row_stats, key=lambda x: x['color_changes'], reverse=True)[:5]]
        }
    
    def _find_detailed_pattern_repeats(self, dot_matrix: np.ndarray) -> Dict[str, Any]:
        """查找详细的图案重复"""
        height, width = dot_matrix.shape
        
        # 水平重复
        horizontal_repeats = []
        for row in range(height):
            row_data = dot_matrix[row]
            for period in range(2, width // 2 + 1):
                if width % period == 0:
                    segments = row_data.reshape(-1, period)
                    if np.all(segments == segments[0]):
                        horizontal_repeats.append(period)
                        break
        
        # 垂直重复
        vertical_repeats = []
        for col in range(width):
            col_data = dot_matrix[:, col]
            for period in range(2, height // 2 + 1):
                if height % period == 0:
                    segments = col_data.reshape(-1, period)
                    if np.all(segments == segments[0]):
                        vertical_repeats.append(period)
                        break
        
        return {
            'horizontal_repeats': horizontal_repeats,
            'vertical_repeats': vertical_repeats,
            'has_pattern_repeat': len(horizontal_repeats) > 0 or len(vertical_repeats) > 0,
            'repeat_complexity': 'high' if not horizontal_repeats and not vertical_repeats else 'low'
        }
    
    def _generate_detailed_row_instructions(self, dot_matrix: np.ndarray, 
                                          color_mapping: Dict, 
                                          organic_spacing: bool) -> List[str]:
        """生成详细的逐行编织说明"""
        instructions = []
        height, width = dot_matrix.shape
        
        for row in range(height):
            row_data = dot_matrix[row]
            instruction_parts = []
            
            current_color = row_data[0]
            count = 1
            
            for col in range(1, width):
                if row_data[col] == current_color:
                    count += 1
                else:
                    color_name = color_mapping.get(current_color, {}).get('name', f'颜色{current_color}')
                    
                    if organic_spacing and count > 10:
                        instruction_parts.append(f"{color_name} {count}针 (建议分段编织)")
                    else:
                        instruction_parts.append(f"{color_name} {count}针")
                    
                    current_color = row_data[col]
                    count = 1
            
            # 添加最后一段
            color_name = color_mapping.get(current_color, {}).get('name', f'颜色{current_color}')
            if organic_spacing and count > 10:
                instruction_parts.append(f"{color_name} {count}针 (建议分段编织)")
            else:
                instruction_parts.append(f"{color_name} {count}针")
            
            # 组合指令
            instruction = f"第{row + 1}行: " + ", ".join(instruction_parts)
            
            # 添加复杂度提示
            color_changes = len(instruction_parts) - 1
            if color_changes > 5:
                instruction += " [高复杂度行]"
            elif color_changes == 0:
                instruction += " [单色行]"
            
            instructions.append(instruction)
        
        return instructions
    
    def _analyze_gradient_transitions(self, dot_matrix: np.ndarray) -> Dict[str, Any]:
        """分析渐变过渡"""
        # 分析水平渐变
        horizontal_gradients = []
        for row in range(dot_matrix.shape[0]):
            row_data = dot_matrix[row]
            gradient_score = self._calculate_gradient_smoothness(row_data)
            horizontal_gradients.append(gradient_score)
        
        # 分析垂直渐变
        vertical_gradients = []
        for col in range(dot_matrix.shape[1]):
            col_data = dot_matrix[:, col]
            gradient_score = self._calculate_gradient_smoothness(col_data)
            vertical_gradients.append(gradient_score)
        
        return {
            'horizontal_gradient_quality': float(np.mean(horizontal_gradients)),
            'vertical_gradient_quality': float(np.mean(vertical_gradients)),
            'overall_gradient_quality': float(np.mean(horizontal_gradients + vertical_gradients)),
            'smooth_transition_percentage': float(
                np.sum(np.array(horizontal_gradients + vertical_gradients) > 0.7) / 
                len(horizontal_gradients + vertical_gradients) * 100
            )
        }
    
    def _calculate_gradient_smoothness(self, data: np.ndarray) -> float:
        """计算渐变平滑度"""
        if len(data) < 2:
            return 1.0
        
        # 计算相邻元素的差异
        differences = np.abs(np.diff(data.astype(float)))
        
        # 平滑度与差异成反比
        max_possible_diff = np.max(data) - np.min(data)
        if max_possible_diff == 0:
            return 1.0
        
        smoothness = 1.0 - np.mean(differences) / max_possible_diff
        return max(0.0, min(1.0, smoothness))
    
    def _analyze_pattern_complexity(self, dot_matrix: np.ndarray) -> Dict[str, Any]:
        """分析图案复杂度"""
        # 局部复杂度分析
        local_complexities = []
        window_size = 5
        
        for i in range(0, dot_matrix.shape[0] - window_size, window_size):
            for j in range(0, dot_matrix.shape[1] - window_size, window_size):
                window = dot_matrix[i:i+window_size, j:j+window_size]
                complexity = len(np.unique(window)) / (window_size * window_size)
                local_complexities.append(complexity)
        
        # 全局复杂度指标
        global_complexity = len(np.unique(dot_matrix)) / dot_matrix.size
        
        return {
            'local_complexity_mean': float(np.mean(local_complexities)),
            'local_complexity_std': float(np.std(local_complexities)),
            'global_complexity': float(global_complexity),
            'complexity_distribution': {
                'low': float(np.sum(np.array(local_complexities) < 0.3) / len(local_complexities)),
                'medium': float(np.sum((np.array(local_complexities) >= 0.3) & 
                                     (np.array(local_complexities) < 0.7)) / len(local_complexities)),
                'high': float(np.sum(np.array(local_complexities) >= 0.7) / len(local_complexities))
            }
        }
    
    def _assess_knitting_difficulty(self, dot_matrix: np.ndarray, 
                                  knitting_instructions: List[Dict]) -> Dict[str, Any]:
        """评估编织难度"""
        # 颜色变化频率
        total_color_changes = sum(len(row['instructions']) - 1 for row in knitting_instructions)
        change_frequency = total_color_changes / dot_matrix.shape[0]
        
        # 最长连续段
        max_continuous = 0
        for row in knitting_instructions:
            for instruction in row['instructions']:
                max_continuous = max(max_continuous, instruction['count'])
        
        # 难度评分
        difficulty_factors = {
            'color_changes_per_row': change_frequency,
            'max_continuous_stitches': max_continuous,
            'total_colors': len(np.unique(dot_matrix)),
            'pattern_irregularity': np.std([len(row['instructions']) for row in knitting_instructions])
        }
        
        # 综合难度评分
        difficulty_score = (
            min(change_frequency / 5, 1.0) * 0.3 +  # 颜色变化
            min(max_continuous / 50, 1.0) * 0.2 +   # 长段处理
            min(len(np.unique(dot_matrix)) / 10, 1.0) * 0.3 +  # 颜色数量
            min(difficulty_factors['pattern_irregularity'] / 3, 1.0) * 0.2  # 不规则性
        )
        
        return {
            'difficulty_score': float(difficulty_score),
            'difficulty_level': self._classify_difficulty(difficulty_score),
            'difficulty_factors': {k: float(v) for k, v in difficulty_factors.items()},
            'skill_requirements': self._determine_skill_requirements(difficulty_score),
            'time_investment': self._estimate_time_investment(difficulty_score, dot_matrix.size)
        }
    
    def _classify_difficulty(self, score: float) -> str:
        """分类难度等级"""
        if score < 0.3:
            return "初学者友好"
        elif score < 0.5:
            return "需要基础技能"
        elif score < 0.7:
            return "中等难度"
        else:
            return "高级技能要求"
    
    def _determine_skill_requirements(self, difficulty_score: float) -> List[str]:
        """确定技能要求"""
        requirements = ["基础编织技能"]
        
        if difficulty_score > 0.3:
            requirements.append("多色编织经验")
        
        if difficulty_score > 0.5:
            requirements.append("图案编织技能")
            requirements.append("颜色管理能力")
        
        if difficulty_score > 0.7:
            requirements.append("高级编织技巧")
            requirements.append("复杂图案处理经验")
        
        return requirements
    
    def _estimate_time_investment(self, difficulty_score: float, total_stitches: int) -> Dict[str, Any]:
        """估算时间投入"""
        base_time_per_stitch = 0.5  # 秒
        difficulty_multiplier = 1 + difficulty_score * 2
        
        estimated_seconds = total_stitches * base_time_per_stitch * difficulty_multiplier
        estimated_hours = estimated_seconds / 3600
        
        return {
            'estimated_hours': round(estimated_hours, 1),
            'estimated_sessions': int(np.ceil(estimated_hours / 3)),  # 假设每次3小时
            'daily_progress_stitches': int(total_stitches / max(1, estimated_hours / 2))  # 假设每天2小时
        }
