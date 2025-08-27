import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from sklearn.cluster import KMeans
import scipy.ndimage as ndimage
from skimage import segmentation, filters, morphology
from typing import Dict, List, Tuple, Any
import math
from .sock_detector import SockShapeDetector
from .sock_pattern_processor import SockPatternProcessor
from .sock_pattern_processor_v2 import SockPatternProcessorV2
from .image_optimizer import ImageOutputOptimizer, create_optimization_preset

class EnhancedImageAnalyzer:
    """增强型图像分析器，专注于生成高质量手工风格的点阵图案"""
    
    def __init__(self):
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        # 增强处理参数
        self.edge_enhancement = True
        self.detail_preservation = True
        self.organic_spacing = True
        # 初始化袜子检测器
        self.sock_detector = SockShapeDetector()
        # 初始化专业袜子图案处理器
        self.sock_processor = SockPatternProcessor()
        # 初始化透明背景处理器
        self.sock_processor_v2 = SockPatternProcessorV2()
        # 初始化图像输出优化器
        self.output_optimizer = ImageOutputOptimizer()
        
    def analyze_image_enhanced(self, image_path: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        增强型图像分析，生成接近手工质量的设计，集成袜子检测功能
        
        Args:
            image_path: 图像文件路径
            parameters: 分析参数
        
        Returns:
            增强的分析结果，包含袜子检测信息
        """
        # 读取并预处理图像
        image = self._load_and_preprocess_image(image_path)
        
        # 袜子检测
        sock_detection_result = self.sock_detector.detect_sock_shape(image_path)
        is_sock = sock_detection_result['is_sock']
        detection_confidence = sock_detection_result['confidence']
        detection_method = sock_detection_result['detection_method']
        
        # 根据检测结果决定处理策略
        quality_mode = parameters.get('quality_mode', 'high')
        professional_processing_result = None
        
        if is_sock and sock_detection_result.get('sock_region') is not None and quality_mode == 'professional':
            # 专业模式：使用透明背景袜子图案处理器
            print("🧦 检测到袜子，使用专业图案处理（透明背景）...")
            
            # 检查是否需要透明背景处理
            if parameters.get('transparent_background', True):
                sock_processing_result = self.sock_processor_v2.process_sock_image(image_path, parameters)
                processed_image_source = sock_processing_result['final_pattern']
                processing_mode = "专业袜子图案提取（透明背景）"
                
                # 转换RGBA到RGB用于后续处理
                if len(processed_image_source.shape) == 3 and processed_image_source.shape[2] == 4:
                    # 保留Alpha通道信息，但转换为RGB进行后续处理
                    alpha_channel = processed_image_source[:, :, 3]
                    rgb_part = processed_image_source[:, :, :3]
                    # 对于透明像素，使用白色背景
                    white_bg = np.ones_like(rgb_part) * 255
                    mask = alpha_channel[..., np.newaxis] / 255.0
                    processed_image_source = (rgb_part * mask + white_bg * (1 - mask)).astype(np.uint8)
            else:
                # 使用原始处理器
                sock_processing_result = self.sock_processor.process_sock_image(image_path, parameters)
                processed_image_source = sock_processing_result['final_pattern']
                processing_mode = "专业袜子图案提取"
            
            # 保存专业处理结果
            professional_processing_result = {
                'pattern_extracted': sock_processing_result.get('pattern_extracted', True),
                'symmetry_generated': sock_processing_result.get('symmetry_generated', True),
                'pattern_completed': sock_processing_result.get('pattern_completed', True)
            }
            
            # 保存处理阶段（可选）
            if parameters.get('save_stages', False):
                self.sock_processor.save_pattern_stages(sock_processing_result)
        elif is_sock and sock_detection_result.get('sock_region') is not None:
            # 标准模式：简单袜子图案提取
            sock_region = sock_detection_result['sock_region']
            processed_image_source = self._extract_sock_pattern(image, sock_region)
            processing_mode = "袜子图案提取"
        else:
            # 不是袜子：处理整个图像
            processed_image_source = image
            processing_mode = "完整图像处理"
        
        # 获取参数
        max_colors = parameters.get('max_colors', 10)
        target_width = parameters.get('target_width', 200)  # 提高默认分辨率
        target_height = parameters.get('target_height', 200)
        quality_mode = parameters.get('quality_mode', 'high')  # low/medium/high
        preserve_details = parameters.get('preserve_details', True)
        organic_style = parameters.get('organic_style', True)
        
        # 高质量图像增强
        enhanced_image = self._enhance_image_quality(processed_image_source, quality_mode)
        
        # 智能分辨率调整
        processed_image = self._intelligent_resize(
            enhanced_image, target_width, target_height, preserve_details
        )
        
        # 增强型颜色分析
        color_analysis = self._enhanced_color_analysis(processed_image, max_colors)
        
        # 细节保留的形状分析
        shape_analysis = self._detailed_shape_analysis(processed_image)
        
        # 有机布局分析
        layout_analysis = self._organic_layout_analysis(processed_image, organic_style)
        
        # 边缘增强处理
        edge_enhanced = self._enhance_edges_and_details(processed_image)
        
        # 应用输出优化
        optimization_result = self._apply_output_optimization(edge_enhanced, parameters)
        
        # 处理镜像图案生成
        if parameters.get('generate_mirrored_pattern', True):
            # 生成镜像图案
            mirrored_pattern = np.fliplr(processed_image_source)
            processed_image_source = np.concatenate((processed_image_source, mirrored_pattern), axis=1)
            processing_mode += " + 镜像图案生成"

        # 应用遮罩以确保图案仅限于袜子形状内
        if is_sock and sock_detection_result.get('sock_region') is not None:
            # 获取袜子遮罩
            sock_mask = sock_detection_result.get('sock_mask')  # 假设检测结果包含遮罩
            if sock_mask is not None:
                # 应用遮罩，将图案限制在袜子形状内
                processed_image_source = cv2.bitwise_and(processed_image_source, processed_image_source, mask=sock_mask)
                processing_mode += " + 应用袜子遮罩"

                # 生成点阵图
                num_colors = parameters.get('max_colors', 6)  # 默认最大颜色数为6
                pixelated_pattern = self._generate_pixelated_pattern(processed_image_source, num_colors)
                processed_image_source = pixelated_pattern
                processing_mode += " + 点阵图生成"
        
        return {
            'original_dimensions': image.shape[:2],
            'target_dimensions': (target_height, target_width),
            'resized_image': processed_image,  # 添加这个字段以保持兼容性
            'enhanced_image': edge_enhanced,
            'optimized_image': optimization_result['optimized_image'],
            'color_analysis': color_analysis,
            'shape_analysis': shape_analysis,
            'layout_analysis': layout_analysis,
            'quality_metrics': self._calculate_quality_metrics(processed_image),
            'processing_notes': self._generate_processing_notes(parameters),
            'optimization_info': {
                'output_format': optimization_result.get('output_format', 'PNG'),
                'resolution': f"{optimization_result.get('optimized_size', (0, 0))[1]}x{optimization_result.get('optimized_size', (0, 0))[0]}",
                'color_depth': '8bit',
                'file_size': f"{optimization_result.get('optimization_info', {}).get('estimated_file_size_kb', 0):.1f} KB",
                'applied_optimizations': optimization_result.get('optimization_info', {}).get('applied_optimizations', []),
                **optimization_result.get('optimization_info', {})
            },
            # 袜子检测结果
            'sock_detection': {
                'is_sock': is_sock,
                'confidence': detection_confidence,
                'method': detection_method,
                'processing_mode': processing_mode
            },
            # 专业处理结果（如果有）
            'professional_processing': professional_processing_result
        }
    
    def _load_and_preprocess_image(self, image_path: str) -> np.ndarray:
        """加载并预处理图像"""
        # 使用PIL加载以获得更好的质量
        pil_image = Image.open(image_path)
        
        # 确保为RGB模式
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # 应用轻微的锐化以增强细节
        pil_image = pil_image.filter(ImageFilter.UnsharpMask(radius=1, percent=110, threshold=1))
        
        return np.array(pil_image)
    
    def _enhance_image_quality(self, image: np.ndarray, quality_mode: str) -> np.ndarray:
        """图像质量增强"""
        pil_image = Image.fromarray(image)
        
        if quality_mode == 'high':
            # 高质量模式：增强对比度和锐度
            enhancer = ImageEnhance.Contrast(pil_image)
            pil_image = enhancer.enhance(1.2)
            
            enhancer = ImageEnhance.Sharpness(pil_image)
            pil_image = enhancer.enhance(1.3)
            
            # 降噪但保留细节
            pil_image = pil_image.filter(ImageFilter.MedianFilter(size=3))
            
        elif quality_mode == 'medium':
            # 中等质量模式：适度增强
            enhancer = ImageEnhance.Contrast(pil_image)
            pil_image = enhancer.enhance(1.1)
            
            enhancer = ImageEnhance.Sharpness(pil_image)
            pil_image = enhancer.enhance(1.2)
        
        return np.array(pil_image)
    
    def _intelligent_resize(self, image: np.ndarray, target_width: int, 
                          target_height: int, preserve_details: bool) -> np.ndarray:
        """智能尺寸调整，保留重要细节"""
        height, width = image.shape[:2]
        
        if preserve_details:
            # 使用双三次插值以获得更好的质量
            pil_image = Image.fromarray(image)
            
            # 先放大到更高分辨率，然后缩小以保留细节
            temp_width = target_width * 2
            temp_height = target_height * 2
            
            # 高质量放大
            temp_image = pil_image.resize((temp_width, temp_height), Image.Resampling.LANCZOS)
            
            # 应用细节增强
            temp_image = temp_image.filter(ImageFilter.DETAIL)
            
            # 最终调整到目标尺寸
            final_image = temp_image.resize((target_width, target_height), Image.Resampling.LANCZOS)
            
            return np.array(final_image)
        else:
            # 标准调整
            pil_image = Image.fromarray(image)
            resized = pil_image.resize((target_width, target_height), Image.Resampling.LANCZOS)
            return np.array(resized)
    
    def _enhanced_color_analysis(self, image: np.ndarray, max_colors: int) -> Dict[str, Any]:
        """增强型颜色分析，支持更平滑的颜色过渡"""
        height, width = image.shape[:2]
        pixels = image.reshape(-1, 3).astype(np.float32)
        
        # 使用改进的聚类算法
        if len(np.unique(pixels.view(np.void), axis=0)) <= max_colors:
            # 如果颜色数已经足够少，直接使用
            unique_colors = np.unique(pixels.view(np.void), axis=0).view(np.uint8).reshape(-1, 3)
            colors = unique_colors.astype(float)
            
            # 计算每种颜色的频率
            labels = np.zeros(len(pixels), dtype=int)
            for i, color in enumerate(colors):
                mask = np.all(pixels == color, axis=1)
                labels[mask] = i
        else:
            # 使用KMeans++初始化以获得更好的颜色分布
            kmeans = KMeans(
                n_clusters=max_colors, 
                init='k-means++',
                n_init=20,  # 增加初始化次数
                max_iter=500,  # 增加迭代次数
                random_state=42,
                algorithm='lloyd'
            )
            labels = kmeans.fit_predict(pixels)
            colors = kmeans.cluster_centers_
        
        # 计算颜色统计
        unique_labels, counts = np.unique(labels, return_counts=True)
        proportions = counts / len(labels)
        
        # 创建增强的颜色调色板
        color_palette = []
        for i, (color, proportion) in enumerate(zip(colors, proportions)):
            color_rgb = color.astype(int)
            
            # 计算颜色的感知亮度
            luminance = 0.299 * color_rgb[0] + 0.587 * color_rgb[1] + 0.114 * color_rgb[2]
            
            # 计算颜色的饱和度
            saturation = (np.max(color_rgb) - np.min(color_rgb)) / 255.0 if np.max(color_rgb) > 0 else 0
            
            color_palette.append({
                'id': i,
                'rgb': color_rgb.tolist(),
                'hex': '#{:02x}{:02x}{:02x}'.format(color_rgb[0], color_rgb[1], color_rgb[2]),
                'proportion': float(proportion),
                'luminance': float(luminance),
                'saturation': float(saturation),
                'is_dominant': proportion > 0.1,
                'color_role': self._classify_color_role(color_rgb, proportion)
            })
        
        # 按重要性排序（考虑比例和饱和度）
        color_palette.sort(key=lambda x: (x['proportion'] * (1 + x['saturation'])), reverse=True)
        
        # 生成颜色过渡映射
        gradient_map = self._create_gradient_mapping(color_palette)
        
        return {
            'palette': color_palette,
            'dominant_colors': [c for c in color_palette if c['is_dominant']],
            'total_colors': len(color_palette),
            'gradient_mapping': gradient_map,
            'color_harmony': self._analyze_color_harmony(color_palette),
            'labels': labels.reshape(height, width)
        }
    
    def _detailed_shape_analysis(self, image: np.ndarray) -> Dict[str, Any]:
        """详细的形状分析，保留更多细节"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 多尺度边缘检测
        edges_canny = cv2.Canny(gray, 30, 100)
        edges_sobel = filters.sobel(gray)
        edges_combined = np.maximum(edges_canny, (edges_sobel * 255).astype(np.uint8))
        
        # 形态学操作以连接边缘
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edges_closed = cv2.morphologyEx(edges_combined, cv2.MORPH_CLOSE, kernel)
        
        # 查找轮廓
        contours, hierarchy = cv2.findContours(edges_closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        # 分析形状特征
        shapes = []
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            if area > 50:  # 过滤小轮廓
                perimeter = cv2.arcLength(contour, True)
                
                # 轮廓近似
                epsilon = 0.01 * perimeter  # 更精确的近似
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # 边界框和最小外接矩形
                x, y, w, h = cv2.boundingRect(contour)
                rect = cv2.minAreaRect(contour)
                
                # 计算形状特征
                aspect_ratio = float(w) / h if h > 0 else 0
                extent = float(area) / (w * h) if w * h > 0 else 0
                solidity = float(area) / cv2.contourArea(cv2.convexHull(contour)) if cv2.contourArea(cv2.convexHull(contour)) > 0 else 0
                
                # 计算圆形度
                circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
                
                shapes.append({
                    'id': i,
                    'area': float(area),
                    'perimeter': float(perimeter),
                    'vertices': len(approx),
                    'bounding_box': [int(x), int(y), int(w), int(h)],
                    'center': [int(x + w/2), int(y + h/2)],
                    'aspect_ratio': aspect_ratio,
                    'extent': extent,
                    'solidity': solidity,
                    'circularity': circularity,
                    'shape_type': self._classify_shape(len(approx), circularity, aspect_ratio)
                })
        
        return {
            'shapes': shapes,
            'total_shapes': len(shapes),
            'edge_density': float(np.sum(edges_combined > 0) / edges_combined.size),
            'shape_distribution': self._analyze_shape_distribution(shapes),
            'detail_level': self._calculate_detail_level(edges_combined)
        }
    
    def _organic_layout_analysis(self, image: np.ndarray, organic_style: bool) -> Dict[str, Any]:
        """有机布局分析，模拟手工制作的自然性"""
        height, width = image.shape[:2]
        
        if organic_style:
            # 使用更细的网格以捕获更多细节
            grid_size = 8
        else:
            grid_size = 4
        
        grid_height = height // grid_size
        grid_width = width // grid_size
        
        grid_analysis = []
        for i in range(grid_size):
            for j in range(grid_size):
                y1 = i * grid_height
                y2 = min((i + 1) * grid_height, height)
                x1 = j * grid_width
                x2 = min((j + 1) * grid_width, width)
                
                grid_region = image[y1:y2, x1:x2]
                
                # 计算区域特征
                mean_color = np.mean(grid_region, axis=(0, 1))
                std_color = np.std(grid_region, axis=(0, 1))
                
                # 计算纹理特征
                gray_region = cv2.cvtColor(grid_region, cv2.COLOR_RGB2GRAY)
                texture_energy = np.var(gray_region)
                
                # 计算边缘密度
                edges = cv2.Canny(gray_region, 50, 150)
                edge_density = np.sum(edges > 0) / edges.size
                
                grid_analysis.append({
                    'position': [i, j],
                    'bounds': [int(x1), int(y1), int(x2), int(y2)],
                    'mean_color': mean_color.tolist(),
                    'color_variance': float(np.mean(std_color)),
                    'texture_energy': float(texture_energy),
                    'edge_density': float(edge_density),
                    'importance_score': float(texture_energy * edge_density)
                })
        
        # 计算布局特征
        layout_features = {
            'grid_analysis': grid_analysis,
            'grid_size': grid_size,
            'symmetry_score': self._calculate_enhanced_symmetry(image),
            'complexity_score': self._calculate_enhanced_complexity(image),
            'balance_score': self._calculate_visual_balance(image),
            'rhythm_score': self._calculate_pattern_rhythm(image) if organic_style else 0.5
        }
        
        return layout_features
    
    def _enhance_edges_and_details(self, image: np.ndarray) -> np.ndarray:
        """边缘和细节增强"""
        # 转换为PIL图像进行高质量处理
        pil_image = Image.fromarray(image)
        
        # 应用细节增强滤镜
        enhanced = pil_image.filter(ImageFilter.DETAIL)
        
        # 轻微锐化
        enhanced = enhanced.filter(ImageFilter.UnsharpMask(radius=1.5, percent=150, threshold=1))
        
        # 边缘增强
        enhanced = enhanced.filter(ImageFilter.EDGE_ENHANCE_MORE)
        
        return np.array(enhanced)
    
    def _classify_color_role(self, color_rgb: np.ndarray, proportion: float) -> str:
        """分类颜色在设计中的作用"""
        if proportion > 0.4:
            return "主色"
        elif proportion > 0.2:
            return "辅助色"
        elif proportion > 0.1:
            return "装饰色"
        else:
            return "点缀色"
    
    def _create_gradient_mapping(self, color_palette: List[Dict]) -> List[Dict]:
        """创建颜色渐变映射"""
        gradient_map = []
        
        for i, color1 in enumerate(color_palette):
            for j, color2 in enumerate(color_palette[i+1:], i+1):
                # 计算颜色间的距离
                rgb1 = np.array(color1['rgb'])
                rgb2 = np.array(color2['rgb'])
                distance = np.linalg.norm(rgb1 - rgb2)
                
                if distance < 100:  # 相近的颜色可以平滑过渡
                    gradient_map.append({
                        'from_color': color1['id'],
                        'to_color': color2['id'],
                        'distance': float(distance),
                        'transition_quality': 'smooth' if distance < 50 else 'moderate'
                    })
        
        return gradient_map
    
    def _analyze_color_harmony(self, color_palette: List[Dict]) -> Dict[str, Any]:
        """分析颜色和谐度"""
        if len(color_palette) < 2:
            return {'harmony_score': 1.0, 'harmony_type': 'monochromatic'}
        
        # 转换为HSV以分析色相关系
        hsv_colors = []
        for color in color_palette:
            rgb = np.array(color['rgb']).reshape(1, 1, 3).astype(np.uint8)
            hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[0, 0]
            hsv_colors.append(hsv)
        
        # 分析色相分布
        hues = [hsv[0] for hsv in hsv_colors]
        hue_range = max(hues) - min(hues) if len(hues) > 1 else 0
        
        # 确定和谐类型
        if hue_range < 30:
            harmony_type = 'analogous'
            harmony_score = 0.9
        elif hue_range > 150:
            harmony_type = 'complementary'
            harmony_score = 0.8
        else:
            harmony_type = 'triadic'
            harmony_score = 0.7
        
        return {
            'harmony_score': harmony_score,
            'harmony_type': harmony_type,
            'hue_range': float(hue_range)
        }
    
    def _classify_shape(self, vertices: int, circularity: float, aspect_ratio: float) -> str:
        """分类形状类型"""
        if circularity > 0.7:
            return "圆形"
        elif vertices == 3:
            return "三角形"
        elif vertices == 4:
            if 0.8 <= aspect_ratio <= 1.2:
                return "正方形"
            else:
                return "矩形"
        elif vertices > 6:
            return "多边形"
        else:
            return "不规则形状"
    
    def _analyze_shape_distribution(self, shapes: List[Dict]) -> Dict[str, int]:
        """分析形状分布"""
        distribution = {}
        for shape in shapes:
            shape_type = shape['shape_type']
            distribution[shape_type] = distribution.get(shape_type, 0) + 1
        return distribution
    
    def _calculate_detail_level(self, edges: np.ndarray) -> float:
        """计算细节水平"""
        # 计算边缘的连续性和密度
        edge_density = np.sum(edges > 0) / edges.size
        
        # 计算边缘的分布均匀性
        if edge_density > 0:
            edge_points = np.where(edges > 0)
            if len(edge_points[0]) > 0:
                edge_variance = np.var(edge_points[0]) + np.var(edge_points[1])
                detail_level = edge_density * (1 + edge_variance / (edges.shape[0] * edges.shape[1]))
            else:
                detail_level = edge_density
        else:
            detail_level = 0
        
        return min(float(detail_level), 1.0)
    
    def _calculate_enhanced_symmetry(self, image: np.ndarray) -> float:
        """计算增强的对称性"""
        height, width = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY).astype(np.float32)
        
        # 水平对称性
        left_half = gray[:, :width//2]
        right_half = gray[:, width//2:]
        right_half_flipped = np.fliplr(right_half)
        
        # 调整尺寸
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_width]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # 使用结构相似性而不是简单差异
        horizontal_symmetry = 1 - np.mean(np.abs(left_half - right_half_flipped)) / 255
        
        # 垂直对称性
        top_half = gray[:height//2, :]
        bottom_half = gray[height//2:, :]
        bottom_half_flipped = np.flipud(bottom_half)
        
        min_height = min(top_half.shape[0], bottom_half_flipped.shape[0])
        top_half = top_half[:min_height, :]
        bottom_half_flipped = bottom_half_flipped[:min_height, :]
        
        vertical_symmetry = 1 - np.mean(np.abs(top_half - bottom_half_flipped)) / 255
        
        # 综合对称性得分
        symmetry_score = (horizontal_symmetry + vertical_symmetry) / 2
        return max(0.0, min(1.0, float(symmetry_score)))
    
    def _calculate_enhanced_complexity(self, image: np.ndarray) -> float:
        """计算增强的复杂度"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 多尺度复杂度分析
        complexities = []
        
        # 使用不同的核大小计算梯度
        for ksize in [3, 5, 7]:
            grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=ksize)
            grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=ksize)
            gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
            complexity = np.mean(gradient_magnitude) / 255
            complexities.append(complexity)
        
        # 纹理复杂度
        texture_complexity = np.var(gray) / (255 * 255)
        
        # 综合复杂度
        total_complexity = (np.mean(complexities) + texture_complexity) / 2
        return min(float(total_complexity), 1.0)
    
    def _calculate_visual_balance(self, image: np.ndarray) -> float:
        """计算视觉平衡度"""
        height, width = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY).astype(np.float32)
        
        # 计算重心
        y_coords, x_coords = np.mgrid[0:height, 0:width]
        total_weight = np.sum(gray)
        
        if total_weight > 0:
            center_x = np.sum(x_coords * gray) / total_weight
            center_y = np.sum(y_coords * gray) / total_weight
            
            # 计算与几何中心的偏差
            geometric_center_x = width / 2
            geometric_center_y = height / 2
            
            deviation_x = abs(center_x - geometric_center_x) / geometric_center_x
            deviation_y = abs(center_y - geometric_center_y) / geometric_center_y
            
            balance_score = 1 - (deviation_x + deviation_y) / 2
        else:
            balance_score = 0
        
        return max(0.0, min(1.0, float(balance_score)))
    
    def _calculate_pattern_rhythm(self, image: np.ndarray) -> float:
        """计算图案韵律感"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 计算水平和垂直方向的周期性
        horizontal_profile = np.mean(gray, axis=0)
        vertical_profile = np.mean(gray, axis=1)
        
        # 使用自相关分析周期性
        def autocorrelation(signal):
            signal = signal - np.mean(signal)
            correlation = np.correlate(signal, signal, mode='full')
            return correlation[correlation.size // 2:]
        
        h_autocorr = autocorrelation(horizontal_profile)
        v_autocorr = autocorrelation(vertical_profile)
        
        # 寻找峰值以确定周期性
        h_peaks = len([i for i in range(1, len(h_autocorr)-1) 
                      if h_autocorr[i] > h_autocorr[i-1] and h_autocorr[i] > h_autocorr[i+1]
                      and h_autocorr[i] > np.max(h_autocorr) * 0.3])
        
        v_peaks = len([i for i in range(1, len(v_autocorr)-1)
                      if v_autocorr[i] > v_autocorr[i-1] and v_autocorr[i] > v_autocorr[i+1]
                      and v_autocorr[i] > np.max(v_autocorr) * 0.3])
        
        # 韵律得分基于周期性的存在
        rhythm_score = min((h_peaks + v_peaks) / 10, 1.0)
        return float(rhythm_score)
    
    def _calculate_quality_metrics(self, image: np.ndarray) -> Dict[str, float]:
        """计算图像质量指标"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 清晰度 (基于拉普拉斯算子)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(sharpness / 1000, 1.0)  # 标准化
        
        # 对比度
        contrast = gray.std()
        contrast_score = min(contrast / 128, 1.0)  # 标准化
        
        # 亮度分布
        brightness_mean = gray.mean()
        brightness_score = 1 - abs(brightness_mean - 128) / 128  # 最佳亮度在中间
        
        # 颜色丰富度
        color_channels = cv2.split(cv2.cvtColor(image, cv2.COLOR_RGB2HSV))
        saturation_mean = color_channels[1].mean()
        saturation_score = min(saturation_mean / 255, 1.0)
        
        return {
            'sharpness': float(sharpness_score),
            'contrast': float(contrast_score),
            'brightness': float(brightness_score),
            'saturation': float(saturation_score),
            'overall_quality': float((sharpness_score + contrast_score + brightness_score + saturation_score) / 4)
        }
    
    def _generate_processing_notes(self, parameters: Dict[str, Any]) -> List[str]:
        """生成处理说明"""
        notes = []
        
        quality_mode = parameters.get('quality_mode', 'medium')
        notes.append(f"质量模式: {quality_mode}")
        
        if parameters.get('preserve_details', False):
            notes.append("启用细节保留")
        
        if parameters.get('organic_style', False):
            notes.append("启用有机风格处理")
        
        if parameters.get('max_colors', 6) > 8:
            notes.append("高颜色数设置，可能影响编织复杂度")
        
        return notes
    
    def _extract_sock_pattern(self, image: np.ndarray, sock_region: Dict) -> np.ndarray:
        """
        从袜子区域提取图案
        
        Args:
            image: 原始图像
            sock_region: 袜子区域信息
        
        Returns:
            提取的袜子图案图像
        """
        try:
            # 获取袜子区域的边界框
            x, y, w, h = sock_region.get('bbox', (0, 0, image.shape[1], image.shape[0]))
            
            # 确保边界框在图像范围内
            x = max(0, min(x, image.shape[1] - 1))
            y = max(0, min(y, image.shape[0] - 1))
            w = min(w, image.shape[1] - x)
            h = min(h, image.shape[0] - y)
            
            # 提取袜子区域
            sock_crop = image[y:y+h, x:x+w]
            
            if sock_crop.size == 0:
                return image  # 如果裁剪失败，返回原图
            
            # 如果有轮廓信息，进一步精确提取
            if 'contour' in sock_region:
                contour = sock_region['contour']
                # 创建掩码
                mask = np.zeros(image.shape[:2], dtype=np.uint8)
                cv2.fillPoly(mask, [contour], 255)
                
                # 应用掩码提取袜子区域
                masked_image = cv2.bitwise_and(image, image, mask=mask)
                
                # 裁剪到袜子区域
                sock_crop = masked_image[y:y+h, x:x+w]
            
            # 图案增强处理
            enhanced_pattern = self._enhance_sock_pattern(sock_crop)
            
            return enhanced_pattern
            
        except Exception as e:
            print(f"袜子图案提取失败: {e}")
            return image  # 失败时返回原图
    
    def _enhance_sock_pattern(self, pattern_image: np.ndarray) -> np.ndarray:
        """
        增强袜子图案质量
        
        Args:
            pattern_image: 袜子图案图像
        
        Returns:
            增强后的图案
        """
        # 转换为PIL图像进行增强
        pil_image = Image.fromarray(cv2.cvtColor(pattern_image, cv2.COLOR_BGR2RGB))
        
        # 锐化处理
        sharpener = ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3)
        enhanced = pil_image.filter(sharpener)
        
        # 对比度增强
        enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = enhancer.enhance(1.2)
        
        # 饱和度增强
        enhancer = ImageEnhance.Color(enhanced)
        enhanced = enhancer.enhance(1.1)
        
        # 转回OpenCV格式
        enhanced_cv = cv2.cvtColor(np.array(enhanced), cv2.COLOR_RGB2BGR)
        
        # 去噪处理
        denoised = cv2.bilateralFilter(enhanced_cv, 5, 75, 75)
        
        return denoised
    
    def _apply_output_optimization(self, image: np.ndarray, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """应用输出优化"""
        # 根据质量模式选择优化预设
        quality_mode = parameters.get('quality_mode', 'high')
        optimization_preset = parameters.get('optimization_preset', 'auto')
        
        # 自动选择优化预设
        if optimization_preset == 'auto':
            if quality_mode == 'professional':
                optimization_preset = 'pattern_knitting'
            elif quality_mode == 'ultra':
                optimization_preset = 'print_quality'
            elif quality_mode == 'high':
                optimization_preset = 'web_optimized'
            else:
                optimization_preset = 'small_file'
        
        # 获取优化参数
        optimization_params = create_optimization_preset(optimization_preset)
        
        # 更新参数
        optimization_params.update({
            'target_width': parameters.get('target_width', 200),
            'target_height': parameters.get('target_height', 200),
            'max_colors': parameters.get('max_colors', optimization_params.get('max_colors', 64))
        })
        
        # 执行优化
        result = self.output_optimizer.optimize_image_output(image, optimization_params)
        
        print(f"🔧 图像优化: 使用 {optimization_preset} 预设")
        
        return result

    def _generate_pixelated_pattern(self, image: np.ndarray, num_colors: int) -> np.ndarray:
        """
        生成点阵图案，模拟手工编织效果
        
        Args:
            image: 输入图像
            num_colors: 颜色数量
        
        Returns:
            点阵图案图像
        """
        # 转换为PIL图像
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # 调整为较小尺寸以减少颜色
        small_size = (32, 32)  # 先缩小到32x32
        pil_small = pil_image.resize(small_size, Image.Resampling.LANCZOS)
        
        # 量化颜色
        quantized = pil_small.convert('P', palette=Image.ADAPTIVE, colors=num_colors)
        
        # 将量化后的图像转换回RGB
        pil_quantized = quantized.convert('RGB')
        
        # 放大回原始尺寸
        pixelated_image = pil_quantized.resize(pil_image.size, Image.Resampling.NEAREST)
        
        return cv2.cvtColor(np.array(pixelated_image), cv2.COLOR_RGB2BGR)
