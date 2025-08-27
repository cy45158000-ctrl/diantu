#!/usr/bin/env python3
"""
专业袜子图案处理器 - 优化版
专注于透明背景图案提取，只保留袜子上的图案
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from sklearn.cluster import KMeans
import scipy.ndimage as ndimage
from skimage import segmentation, morphology, measure
from typing import Dict, List, Tuple, Any
import math

class SockPatternProcessorV2:
    """专业袜子图案处理器 - 透明背景版本"""
    
    def __init__(self):
        self.background_removal_threshold = 0.85
        self.pattern_extraction_threshold = 0.3
        self.main_color_threshold = 30  # 主体颜色容差
        
    def process_sock_image(self, image_path: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        完整的袜子图像处理流程 - 透明背景模式
        
        Args:
            image_path: 袜子图像路径
            parameters: 处理参数
        
        Returns:
            处理结果，包含透明背景的图案
        """
        print("🧦 开始专业袜子图案提取（透明背景模式）...")
        
        # 1. 图像加载和预处理
        original_image = self._load_image_with_alpha(image_path)
        
        # 2. 智能背景检测和移除
        background_mask = self._detect_and_remove_background(original_image)
        
        # 3. 袜子形状精确提取
        sock_mask, sock_region = self._extract_sock_shape_precise(original_image, background_mask)
        
        # 4. 去除袜子主色，只保留图案
        pattern_only = self._extract_pattern_only(original_image, sock_mask, background_mask)
        
        # 5. 图案区域优化
        refined_pattern = self._refine_pattern_areas(pattern_only)
        
        # 6. 透明背景处理
        transparent_pattern = self._create_transparent_pattern(refined_pattern, sock_mask)
        
        # 7. 图案智能补全（可选）
        if parameters.get('complete_pattern', True):
            completed_pattern = self._intelligent_pattern_completion(transparent_pattern)
        else:
            completed_pattern = transparent_pattern
        
        # 8. 对称生成（可选）
        if parameters.get('generate_symmetry', False):
            symmetric_pattern = self._generate_symmetric_pattern(completed_pattern)
        else:
            symmetric_pattern = completed_pattern
        
        return {
            'original_image': original_image,
            'background_mask': background_mask,
            'sock_mask': sock_mask,
            'pattern_only': pattern_only,
            'refined_pattern': refined_pattern,
            'transparent_pattern': transparent_pattern,
            'final_pattern': symmetric_pattern,
            'pattern_extracted': True,
            'background_removed': True,
            'symmetry_generated': parameters.get('generate_symmetry', False),
            'pattern_completed': parameters.get('complete_pattern', True)
        }
    
    def _load_image_with_alpha(self, image_path) -> np.ndarray:
        """加载图像并确保有Alpha通道"""
        if isinstance(image_path, str):
            # 使用PIL读取以保持透明度支持
            pil_image = Image.open(image_path).convert('RGBA')
            image = np.array(pil_image)
        elif isinstance(image_path, np.ndarray):
            image = image_path
            if len(image.shape) == 3 and image.shape[2] == 3:
                # RGB转RGBA
                alpha_channel = np.ones((image.shape[0], image.shape[1], 1), dtype=image.dtype) * 255
                image = np.concatenate([image, alpha_channel], axis=2)
        else:
            # PIL Image对象
            image = np.array(image_path.convert('RGBA'))
        
        return image
    
    def _detect_and_remove_background(self, image: np.ndarray) -> np.ndarray:
        """
        智能背景检测和移除 - 专注于网格背景和纯色背景
        """
        print("🎯 检测图像背景...")
        
        rgb_image = image[:, :, :3]
        h, w = rgb_image.shape[:2]
        
        # 1. 检测网格背景（如您的图像中的网格）
        gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
        
        # 检测直线（网格线）
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, minLineLength=30, maxLineGap=10)
        
        grid_mask = np.zeros((h, w), dtype=np.uint8)
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                cv2.line(grid_mask, (x1, y1), (x2, y2), 255, 2)
        
        # 2. 检测边缘区域的背景色
        edge_pixels = []
        margin = min(20, min(h, w) // 10)  # 边缘采样区域
        
        # 采样四个边缘区域
        edge_pixels.extend(rgb_image[:margin, :].reshape(-1, 3))
        edge_pixels.extend(rgb_image[-margin:, :].reshape(-1, 3))
        edge_pixels.extend(rgb_image[:, :margin].reshape(-1, 3))
        edge_pixels.extend(rgb_image[:, -margin:].reshape(-1, 3))
        
        edge_pixels = np.array(edge_pixels)
        
        # 3. 分析背景颜色
        background_mask = np.zeros((h, w), dtype=np.uint8)
        
        if len(edge_pixels) > 100:
            # 使用KMeans找出主要背景颜色
            n_clusters = min(3, len(edge_pixels)//50)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            kmeans.fit(edge_pixels)
            
            for bg_color in kmeans.cluster_centers_:
                # 计算与背景颜色的距离
                color_diff = np.sqrt(np.sum((rgb_image - bg_color) ** 2, axis=2))
                
                # 背景阈值：相似度高的像素认为是背景
                threshold = 30  # 颜色容差
                bg_pixels = color_diff < threshold
                background_mask[bg_pixels] = 255
        
        # 4. 结合网格掩码
        background_mask = cv2.bitwise_or(background_mask, grid_mask)
        
        # 5. 形态学操作清理背景掩码
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        background_mask = cv2.morphologyEx(background_mask, cv2.MORPH_CLOSE, kernel)
        
        bg_ratio = np.sum(background_mask > 0) / (h * w) * 100
        print(f"✅ 背景检测完成，背景占比: {bg_ratio:.1f}%")
        
        return background_mask
    
    def _extract_sock_shape_precise(self, image: np.ndarray, background_mask: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        精确袜子形状提取
        """
        print("🧦 精确提取袜子形状...")
        
        rgb_image = image[:, :, :3]
        h, w = rgb_image.shape[:2]
        
        # 1. 创建前景掩码（非背景区域）
        foreground_mask = 255 - background_mask
        
        # 2. 颜色聚类分析前景区域
        foreground_pixels = rgb_image[foreground_mask > 0]
        
        if len(foreground_pixels) > 100:
            # 使用KMeans找出主要的前景颜色（袜子颜色）
            n_clusters = min(8, len(foreground_pixels)//100)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            kmeans.fit(foreground_pixels)
            
            # 创建袜子区域掩码
            sock_mask = np.zeros((h, w), dtype=np.uint8)
            
            for sock_color in kmeans.cluster_centers_:
                color_diff = np.sqrt(np.sum((rgb_image - sock_color) ** 2, axis=2))
                threshold = 50  # 袜子颜色容差
                sock_pixels = (color_diff < threshold) & (foreground_mask > 0)
                sock_mask[sock_pixels] = 255
        else:
            # 如果前景像素太少，直接使用前景掩码
            sock_mask = foreground_mask
        
        # 3. 形态学操作优化袜子形状
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        sock_mask = cv2.morphologyEx(sock_mask, cv2.MORPH_CLOSE, kernel)
        sock_mask = cv2.morphologyEx(sock_mask, cv2.MORPH_OPEN, kernel)
        
        # 4. 找到最大连通区域
        contours, _ = cv2.findContours(sock_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            sock_mask = np.zeros_like(sock_mask)
            cv2.fillPoly(sock_mask, [largest_contour], 255)
            
            x, y, w, h = cv2.boundingRect(largest_contour)
            sock_region = {
                'bbox': (x, y, w, h),
                'contour': largest_contour,
                'area': cv2.contourArea(largest_contour)
            }
        else:
            sock_region = {'bbox': (0, 0, w, h), 'contour': None, 'area': np.sum(sock_mask > 0)}
        
        print(f"✅ 袜子形状提取完成，区域: {sock_region['bbox']}")
        return sock_mask, sock_region
    
    def _extract_pattern_only(self, image: np.ndarray, sock_mask: np.ndarray, background_mask: np.ndarray) -> np.ndarray:
        """
        只提取袜子上的图案，去除主体颜色
        """
        print("🎨 提取袜子图案，去除主体色...")
        
        rgb_image = image[:, :, :3]
        
        # 1. 在袜子区域内分析颜色
        sock_pixels = rgb_image[sock_mask > 0]
        
        if len(sock_pixels) == 0:
            return image
        
        # 2. 识别袜子主体颜色
        n_clusters = min(6, len(sock_pixels)//200)
        if n_clusters > 0:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            kmeans.fit(sock_pixels)
            
            # 找到最大的聚类作为主体颜色
            labels = kmeans.labels_
            unique_labels, counts = np.unique(labels, return_counts=True)
            main_color_idx = unique_labels[np.argmax(counts)]
            main_color = kmeans.cluster_centers_[main_color_idx]
            
            print(f"🎯 袜子主体颜色: RGB{main_color.astype(int)}")
            
            # 3. 创建图案掩码（与主体颜色差异较大的区域）
            color_diff = np.sqrt(np.sum((rgb_image - main_color) ** 2, axis=2))
            
            # 动态阈值：基于颜色分布的百分位数
            sock_color_diffs = color_diff[sock_mask > 0]
            threshold = np.percentile(sock_color_diffs, 75)  # 75%分位数以上认为是图案
            
            pattern_mask = (color_diff > threshold) & (sock_mask > 0)
        else:
            # 如果聚类失败，使用颜色方差方法
            pattern_mask = sock_mask > 0
        
        # 4. 创建透明背景的图案图像
        pattern_image = np.zeros((image.shape[0], image.shape[1], 4), dtype=np.uint8)
        
        # 保留图案区域的原始颜色
        pattern_image[pattern_mask, :3] = rgb_image[pattern_mask]
        pattern_image[pattern_mask, 3] = 255  # 不透明
        
        # 其他区域设为透明
        pattern_image[~pattern_mask, 3] = 0
        
        pattern_ratio = np.sum(pattern_mask) / np.sum(sock_mask > 0) * 100
        print(f"✅ 图案提取完成，图案占袜子面积: {pattern_ratio:.1f}%")
        
        return pattern_image
    
    def _refine_pattern_areas(self, pattern_image: np.ndarray) -> np.ndarray:
        """
        优化图案区域，去除噪声和小的伪影
        """
        print("🔧 优化图案区域...")
        
        alpha_channel = pattern_image[:, :, 3]
        
        # 1. 去除小的连通区域（噪声）
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        cleaned_alpha = cv2.morphologyEx(alpha_channel, cv2.MORPH_OPEN, kernel)
        
        # 2. 填充小洞
        cleaned_alpha = cv2.morphologyEx(cleaned_alpha, cv2.MORPH_CLOSE, kernel)
        
        # 3. 更新图案图像
        refined_pattern = pattern_image.copy()
        refined_pattern[:, :, 3] = cleaned_alpha
        
        print("✅ 图案区域优化完成")
        return refined_pattern
    
    def _create_transparent_pattern(self, pattern_image: np.ndarray, sock_mask: np.ndarray) -> np.ndarray:
        """
        创建透明背景的最终图案
        """
        print("🌟 创建透明背景图案...")
        
        # 确保只有袜子内的图案是可见的
        transparent_pattern = pattern_image.copy()
        
        # 袜子区域外的所有像素设为透明
        transparent_pattern[sock_mask == 0, 3] = 0
        
        # 统计最终的透明像素比例
        total_pixels = transparent_pattern.shape[0] * transparent_pattern.shape[1]
        opaque_pixels = np.sum(transparent_pattern[:, :, 3] > 0)
        transparency_ratio = (total_pixels - opaque_pixels) / total_pixels * 100
        
        print(f"✅ 透明背景处理完成，透明度: {transparency_ratio:.1f}%")
        
        return transparent_pattern
    
    def _intelligent_pattern_completion(self, pattern_image: np.ndarray) -> np.ndarray:
        """
        智能图案补全（简化版）
        """
        print("🧠 智能图案补全...")
        
        # 对于透明背景的图案，主要进行边缘平滑
        alpha_channel = pattern_image[:, :, 3]
        
        if np.sum(alpha_channel > 0) > 0:
            # 轻微的高斯模糊平滑边缘
            smoothed_alpha = cv2.GaussianBlur(alpha_channel, (3, 3), 0.5)
            
            completed_pattern = pattern_image.copy()
            completed_pattern[:, :, 3] = smoothed_alpha
        else:
            completed_pattern = pattern_image
        
        print("✅ 图案补全完成")
        return completed_pattern
    
    def _generate_symmetric_pattern(self, pattern_image: np.ndarray) -> np.ndarray:
        """
        生成对称图案（简化版）
        """
        print("🔄 生成对称图案...")
        
        h, w = pattern_image.shape[:2]
        
        # 简单的水平镜像
        left_half = pattern_image[:, :w//2]
        right_half = np.flip(left_half, axis=1)
        
        symmetric_pattern = np.zeros_like(pattern_image)
        symmetric_pattern[:, :w//2] = left_half
        symmetric_pattern[:, w//2:w//2+right_half.shape[1]] = right_half
        
        print("✅ 对称图案生成完成")
        return symmetric_pattern
