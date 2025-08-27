#!/usr/bin/env python3
"""
专业袜子图案处理器
实现袜子形状提取、图案分离、对称生成等专业功能
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from sklearn.cluster import KMeans
import scipy.ndimage as ndimage
from skimage import segmentation, morphology, measure
from typing import Dict, List, Tuple, Any
import math

class SockPatternProcessor:
    """专业袜子图案处理器"""
    
    def __init__(self):
        self.background_removal_threshold = 0.85
        self.pattern_extraction_threshold = 0.3
        self.symmetry_tolerance = 0.1
        
    def process_sock_image(self, image_path: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        完整的袜子图像处理流程 - 优化版，专注于透明背景图案提取
        
        Args:
            image_path: 袜子图像路径
            parameters: 处理参数
        
        Returns:
            处理结果，包含透明背景的图案
        """
        # 1. 图像准备 - 保持Alpha通道
        if isinstance(image_path, str):
            # 使用PIL读取以保持透明度支持
            pil_image = Image.open(image_path).convert('RGBA')
            original_image = np.array(pil_image)
        else:
            # 如果是numpy数组，转换为RGBA
            if len(image_path.shape) == 3 and image_path.shape[2] == 3:
                # RGB转RGBA
                alpha_channel = np.ones((image_path.shape[0], image_path.shape[1], 1), dtype=image_path.dtype) * 255
                original_image = np.concatenate([image_path, alpha_channel], axis=2)
            else:
                original_image = image_path
        
        print("🧦 开始专业袜子图案提取（透明背景模式）...")
        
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
        
        # 6. 生成对称图案
        symmetric_pattern = self._generate_symmetric_pattern(completed_pattern, parameters)
        
        # 7. 调整尺寸和画布
        final_pattern = self._adjust_canvas_and_size(symmetric_pattern, parameters)
        
        return {
            'original_image': original_image,
            'sock_mask': sock_mask,
            'pattern_image': pattern_image,
            'single_side_pattern': single_side_pattern,
            'completed_pattern': completed_pattern,
            'symmetric_pattern': symmetric_pattern,
            'final_pattern': final_pattern,
            'processing_info': self._generate_processing_info(parameters)
        }
    
    def _extract_sock_shape(self, image: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """提取袜子形状"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        height, width = gray.shape
        
        # 使用多种方法提取袜子轮廓
        # 方法1：边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 方法2：阈值分割
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 方法3：自适应阈值
        adaptive_thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        
        # 结合多种方法
        combined = cv2.bitwise_or(edges, cv2.bitwise_and(thresh, adaptive_thresh))
        
        # 形态学操作清理轮廓
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
        combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel)
        
        # 查找轮廓
        contours, _ = cv2.findContours(combined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            # 如果没有找到轮廓，使用整个图像
            sock_mask = np.ones(gray.shape, dtype=np.uint8) * 255
            sock_region = {'bbox': (0, 0, width, height), 'contour': None}
        else:
            # 选择最大的轮廓作为袜子
            largest_contour = max(contours, key=cv2.contourArea)
            
            # 创建掩码
            sock_mask = np.zeros(gray.shape, dtype=np.uint8)
            cv2.fillPoly(sock_mask, [largest_contour], 255)
            
            # 计算边界框
            x, y, w, h = cv2.boundingRect(largest_contour)
            sock_region = {'bbox': (x, y, w, h), 'contour': largest_contour}
        
        return sock_mask, sock_region
    
    def _extract_pattern_details(self, image: np.ndarray, sock_mask: np.ndarray) -> np.ndarray:
        """去除袜子主色，只保留图案细节"""
        # 应用袜子掩码
        masked_image = cv2.bitwise_and(image, image, mask=sock_mask)
        
        # 转换到LAB色彩空间进行更好的颜色分析
        lab_image = cv2.cvtColor(masked_image, cv2.COLOR_RGB2LAB)
        
        # 提取有效像素（非黑色区域）
        valid_pixels = masked_image[sock_mask > 0]
        
        if len(valid_pixels) == 0:
            return masked_image
        
        # 使用KMeans聚类找到主要颜色
        valid_pixels_reshaped = valid_pixels.reshape(-1, 3)
        
        # 确定聚类数量（主色 + 图案色）
        n_colors = min(8, max(3, len(np.unique(valid_pixels_reshaped, axis=0))))
        
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        kmeans.fit(valid_pixels_reshaped)
        
        # 找到主色（出现频率最高的颜色）
        labels = kmeans.labels_
        unique_labels, counts = np.unique(labels, return_counts=True)
        dominant_color_idx = unique_labels[np.argmax(counts)]
        dominant_color = kmeans.cluster_centers_[dominant_color_idx]
        
        # 创建图案掩码（排除主色区域）
        pattern_mask = np.zeros(image.shape[:2], dtype=np.uint8)
        
        # 重建图像标签
        labels_2d = np.zeros(image.shape[:2], dtype=int)
        valid_coords = np.where(sock_mask > 0)
        labels_2d[valid_coords] = labels
        
        # 标记非主色区域为图案
        pattern_regions = labels_2d != dominant_color_idx
        pattern_mask[pattern_regions & (sock_mask > 0)] = 255
        
        # 形态学操作优化图案区域
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        pattern_mask = cv2.morphologyEx(pattern_mask, cv2.MORPH_OPEN, kernel)
        pattern_mask = cv2.morphologyEx(pattern_mask, cv2.MORPH_CLOSE, kernel)
        
        # 应用图案掩码
        pattern_image = cv2.bitwise_and(image, image, mask=pattern_mask)
        
        # 增强图案对比度
        pattern_image = self._enhance_pattern_contrast(pattern_image, pattern_mask)
        
        return pattern_image
    
    def _extract_single_side_pattern(self, pattern_image: np.ndarray, sock_region: Dict) -> np.ndarray:
        """提取袜子单面图案"""
        bbox = sock_region['bbox']
        x, y, w, h = bbox
        
        # 裁剪到袜子区域
        cropped_pattern = pattern_image[y:y+h, x:x+w]
        
        # 分析袜子方向和形状
        if h > w:  # 竖直方向的袜子
            # 水平分割，取左半部分或右半部分
            mid_x = w // 2
            left_half = cropped_pattern[:, :mid_x]
            right_half = cropped_pattern[:, mid_x:]
            
            # 选择图案更丰富的一半
            left_pattern_density = np.count_nonzero(cv2.cvtColor(left_half, cv2.COLOR_RGB2GRAY))
            right_pattern_density = np.count_nonzero(cv2.cvtColor(right_half, cv2.COLOR_RGB2GRAY))
            
            if left_pattern_density > right_pattern_density:
                single_side = left_half
            else:
                single_side = right_half
        else:  # 水平方向的袜子
            # 垂直分割，取上半部分或下半部分
            mid_y = h // 2
            top_half = cropped_pattern[:mid_y, :]
            bottom_half = cropped_pattern[mid_y:, :]
            
            # 选择图案更丰富的一半
            top_pattern_density = np.count_nonzero(cv2.cvtColor(top_half, cv2.COLOR_RGB2GRAY))
            bottom_pattern_density = np.count_nonzero(cv2.cvtColor(bottom_half, cv2.COLOR_RGB2GRAY))
            
            if top_pattern_density > bottom_pattern_density:
                single_side = top_half
            else:
                single_side = bottom_half
        
        return single_side
    
    def _intelligent_pattern_completion(self, pattern: np.ndarray) -> np.ndarray:
        """智能图案补全"""
        gray = cv2.cvtColor(pattern, cv2.COLOR_RGB2GRAY)
        
        # 创建缺失区域掩码
        missing_mask = (gray == 0).astype(np.uint8) * 255
        
        if np.sum(missing_mask) == 0:
            return pattern  # 没有缺失区域
        
        # 使用形态学操作识别孤立的缺失区域
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        missing_mask = cv2.morphologyEx(missing_mask, cv2.MORPH_CLOSE, kernel)
        
        # 查找缺失区域轮廓
        contours, _ = cv2.findContours(missing_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        completed_pattern = pattern.copy()
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 10:  # 忽略过小的区域
                continue
            
            # 创建单个缺失区域的掩码
            single_mask = np.zeros(gray.shape, dtype=np.uint8)
            cv2.fillPoly(single_mask, [contour], 255)
            
            # 使用OpenCV的inpainting算法补全
            completed_channel = cv2.inpaint(gray, single_mask, 3, cv2.INPAINT_TELEA)
            
            # 将补全结果应用到彩色图像
            for i in range(3):
                channel = completed_pattern[:, :, i]
                completed_channel_color = cv2.inpaint(channel, single_mask, 3, cv2.INPAINT_TELEA)
                completed_pattern[:, :, i] = completed_channel_color
        
        return completed_pattern
    
    def _generate_symmetric_pattern(self, pattern: np.ndarray, parameters: Dict) -> np.ndarray:
        """生成对称图案"""
        target_width = parameters.get('target_width', 200)
        target_height = parameters.get('target_height', 200)
        
        # 调整单面图案尺寸到目标尺寸的一半
        single_width = target_width // 2
        single_height = target_height
        
        # 调整单面图案尺寸
        resized_pattern = cv2.resize(pattern, (single_width, single_height), interpolation=cv2.INTER_LANCZOS4)
        
        # 创建对称图案
        symmetric_pattern = np.zeros((target_height, target_width, 3), dtype=np.uint8)
        
        # 左半部分（原图案）
        symmetric_pattern[:, :single_width] = resized_pattern
        
        # 右半部分（镜像）
        mirrored_pattern = cv2.flip(resized_pattern, 1)  # 水平翻转
        symmetric_pattern[:, single_width:] = mirrored_pattern
        
        return symmetric_pattern
    
    def _adjust_canvas_and_size(self, pattern: np.ndarray, parameters: Dict) -> np.ndarray:
        """调整画布大小和最终尺寸"""
        target_width = parameters.get('target_width', 200)
        target_height = parameters.get('target_height', 200)
        
        # 确保最终尺寸符合要求
        if pattern.shape[1] != target_width or pattern.shape[0] != target_height:
            pattern = cv2.resize(pattern, (target_width, target_height), interpolation=cv2.INTER_LANCZOS4)
        
        # 应用最终的图像增强
        enhanced_pattern = self._apply_final_enhancement(pattern)
        
        return enhanced_pattern
    
    def _enhance_pattern_contrast(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """增强图案对比度"""
        # 转换为PIL图像进行增强
        pil_image = Image.fromarray(image)
        
        # 对比度增强
        enhancer = ImageEnhance.Contrast(pil_image)
        enhanced = enhancer.enhance(1.3)
        
        # 饱和度增强
        enhancer = ImageEnhance.Color(enhanced)
        enhanced = enhancer.enhance(1.2)
        
        # 锐化
        enhanced = enhanced.filter(ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3))
        
        # 转回numpy数组
        enhanced_np = np.array(enhanced)
        
        # 只在图案区域应用增强
        result = image.copy()
        result[mask > 0] = enhanced_np[mask > 0]
        
        return result
    
    def _apply_final_enhancement(self, pattern: np.ndarray) -> np.ndarray:
        """应用最终增强"""
        # 转换为PIL进行高质量处理
        pil_pattern = Image.fromarray(pattern)
        
        # 轻微锐化
        sharpened = pil_pattern.filter(ImageFilter.UnsharpMask(radius=0.5, percent=120, threshold=2))
        
        # 对比度微调
        enhancer = ImageEnhance.Contrast(sharpened)
        enhanced = enhancer.enhance(1.1)
        
        return np.array(enhanced)
    
    def _generate_processing_info(self, parameters: Dict) -> Dict:
        """生成处理信息"""
        return {
            'target_dimensions': (parameters.get('target_height', 200), parameters.get('target_width', 200)),
            'single_side_dimensions': (parameters.get('target_height', 200), parameters.get('target_width', 200) // 2),
            'symmetry_applied': True,
            'pattern_completion': True,
            'background_removal': True,
            'main_color_removal': True
        }
    
    def save_pattern_stages(self, result: Dict, output_dir: str = "pattern_stages"):
        """保存处理各阶段的结果"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        stages = [
            ('01_original', result['original_image']),
            ('02_pattern_extracted', result['pattern_image']),
            ('03_single_side', result['single_side_pattern']),
            ('04_completed', result['completed_pattern']),
            ('05_symmetric', result['symmetric_pattern']),
            ('06_final', result['final_pattern'])
        ]
        
        for stage_name, image in stages:
            if image is not None and image.size > 0:
                filename = os.path.join(output_dir, f"{stage_name}.png")
                if len(image.shape) == 3:
                    pil_image = Image.fromarray(image)
                else:
                    pil_image = Image.fromarray(image, mode='L')
                pil_image.save(filename)
        
        print(f"✅ 处理阶段图像已保存到 {output_dir} 目录")
