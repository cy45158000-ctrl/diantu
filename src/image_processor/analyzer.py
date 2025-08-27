import cv2
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
import os
from typing import Dict, List, Tuple, Any

class ImageAnalyzer:
    """图像分析器，用于分析袜子设计图案"""
    
    def __init__(self):
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
    
    def analyze_image(self, image_path: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析图像，提取颜色、形状和布局信息
        
        Args:
            image_path: 图像文件路径
            parameters: 分析参数
        
        Returns:
            分析结果字典
        """
        # 检查文件是否存在
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图像文件不存在: {image_path}")
        
        # 读取图像
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图像文件: {image_path}")
        
        # 转换为RGB格式
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # 获取分析参数
        max_colors = parameters.get('max_colors', 10)
        target_width = parameters.get('target_width', 100)
        target_height = parameters.get('target_height', 100)
        
        # 执行各种分析
        analysis_result = {
            'original_dimensions': image_rgb.shape[:2],
            'target_dimensions': (target_height, target_width),
            'color_analysis': self._analyze_colors(image_rgb, max_colors),
            'shape_analysis': self._analyze_shapes(image_rgb),
            'layout_analysis': self._analyze_layout(image_rgb),
            'resized_image': self._resize_image(image_rgb, target_width, target_height)
        }
        
        return analysis_result
    
    def _analyze_colors(self, image: np.ndarray, max_colors: int) -> Dict[str, Any]:
        """分析图像中的主要颜色"""
        # 将图像重塑为像素列表
        pixels = image.reshape(-1, 3)
        
        # 使用KMeans聚类提取主要颜色
        kmeans = KMeans(n_clusters=min(max_colors, len(np.unique(pixels.view(np.void), axis=0))), 
                       random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        # 获取颜色中心和比例
        colors = kmeans.cluster_centers_.astype(int)
        labels = kmeans.labels_
        
        # 计算每种颜色的比例
        unique_labels, counts = np.unique(labels, return_counts=True)
        proportions = counts / len(labels)
        
        # 创建颜色调色板
        color_palette = []
        for i, (color, proportion) in enumerate(zip(colors, proportions)):
            color_palette.append({
                'id': i,
                'rgb': color.tolist(),
                'hex': '#{:02x}{:02x}{:02x}'.format(color[0], color[1], color[2]),
                'proportion': float(proportion)
            })
        
        # 按比例排序
        color_palette.sort(key=lambda x: x['proportion'], reverse=True)
        
        return {
            'palette': color_palette,
            'dominant_colors': color_palette[:5],  # 前5种主要颜色
            'total_colors': len(color_palette)
        }
    
    def _analyze_shapes(self, image: np.ndarray) -> Dict[str, Any]:
        """分析图像中的形状和轮廓"""
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 分析形状
        shapes = []
        for i, contour in enumerate(contours):
            if cv2.contourArea(contour) > 100:  # 过滤小轮廓
                # 计算轮廓属性
                area = cv2.contourArea(contour)
                perimeter = cv2.arcLength(contour, True)
                
                # 近似轮廓
                epsilon = 0.02 * perimeter
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # 获取边界框
                x, y, w, h = cv2.boundingRect(contour)
                
                shapes.append({
                    'id': i,
                    'area': float(area),
                    'perimeter': float(perimeter),
                    'vertices': len(approx),
                    'bounding_box': [int(x), int(y), int(w), int(h)],
                    'center': [int(x + w/2), int(y + h/2)]
                })
        
        return {
            'shapes': shapes,
            'total_shapes': len(shapes),
            'edge_density': float(np.sum(edges > 0) / edges.size)
        }
    
    def _analyze_layout(self, image: np.ndarray) -> Dict[str, Any]:
        """分析图像的布局和对象分布"""
        height, width = image.shape[:2]
        
        # 将图像分割为网格来分析分布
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
                
                # 提取网格区域
                grid_region = image[y1:y2, x1:x2]
                
                # 计算网格区域的统计信息
                mean_color = np.mean(grid_region, axis=(0, 1))
                std_color = np.std(grid_region, axis=(0, 1))
                
                grid_analysis.append({
                    'position': [i, j],
                    'bounds': [int(x1), int(y1), int(x2), int(y2)],
                    'mean_color': mean_color.tolist(),
                    'color_variance': float(np.mean(std_color))
                })
        
        return {
            'grid_analysis': grid_analysis,
            'grid_size': grid_size,
            'symmetry_score': self._calculate_symmetry(image),
            'complexity_score': self._calculate_complexity(image)
        }
    
    def _calculate_symmetry(self, image: np.ndarray) -> float:
        """计算图像的对称性得分"""
        height, width = image.shape[:2]
        
        # 水平对称性
        left_half = image[:, :width//2]
        right_half = image[:, width//2:]
        right_half_flipped = np.fliplr(right_half)
        
        # 调整尺寸以匹配
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_width]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # 计算差异
        diff = np.mean(np.abs(left_half.astype(float) - right_half_flipped.astype(float)))
        symmetry_score = max(0, 1 - diff / 255)
        
        return float(symmetry_score)
    
    def _calculate_complexity(self, image: np.ndarray) -> float:
        """计算图像的复杂度得分"""
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 计算梯度来衡量复杂度
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # 标准化复杂度得分
        complexity_score = np.mean(gradient_magnitude) / 255
        
        return float(complexity_score)
    
    def _resize_image(self, image: np.ndarray, target_width: int, target_height: int) -> np.ndarray:
        """调整图像大小以适应目标尺寸"""
        # 使用PIL进行高质量缩放
        pil_image = Image.fromarray(image)
        resized_image = pil_image.resize((target_width, target_height), Image.Resampling.LANCZOS)
        return np.array(resized_image)
    
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """获取图像基本信息"""
        try:
            with Image.open(image_path) as img:
                return {
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'file_size': os.path.getsize(image_path)
                }
        except Exception as e:
            raise ValueError(f"无法获取图像信息: {str(e)}")
