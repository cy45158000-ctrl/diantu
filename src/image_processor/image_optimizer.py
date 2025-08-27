#!/usr/bin/env python3
"""
图像输出优化器
专门用于控制分辨率、格式、颜色深度和文件大小
"""

import cv2
import numpy as np
from PIL import Image, ImageOps
from typing import Dict, List, Tuple, Any, Optional
import os
import math

class ImageOutputOptimizer:
    """图像输出优化器"""
    
    def __init__(self):
        # 优化参数
        self.max_colors = 256  # 最大颜色数
        self.default_quality = 85  # JPEG质量
        self.png_compression_level = 6  # PNG压缩级别
        
    def optimize_image_output(self, image: np.ndarray, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        优化图像输出
        
        Args:
            image: 输入图像
            parameters: 优化参数
        
        Returns:
            优化结果
        """
        # 1. 分辨率控制
        optimized_image = self._control_resolution(image, parameters)
        
        # 2. 颜色深度优化
        optimized_image = self._optimize_color_depth(optimized_image, parameters)
        
        # 3. 颜色数量简化
        optimized_image = self._simplify_colors(optimized_image, parameters)
        
        # 4. 图层和透明度处理
        optimized_image = self._process_transparency(optimized_image, parameters)
        
        # 5. 内容优化
        optimized_image = self._optimize_content(optimized_image, parameters)
        
        return {
            'optimized_image': optimized_image,
            'original_size': image.shape,
            'optimized_size': optimized_image.shape,
            'output_format': parameters.get('output_format', 'PNG'),
            'quality_level': parameters.get('quality_level', 'standard'),
            'optimization_info': self._generate_optimization_info(image, optimized_image, parameters)
        }
    
    def _control_resolution(self, image: np.ndarray, parameters: Dict[str, Any]) -> np.ndarray:
        """分辨率控制"""
        target_width = parameters.get('target_width', 200)
        target_height = parameters.get('target_height', 200)
        max_resolution = parameters.get('max_resolution', 1000)  # 最大分辨率限制
        
        current_height, current_width = image.shape[:2]
        
        # 检查是否超过最大分辨率限制
        if max(current_width, current_height) > max_resolution:
            # 计算缩放比例
            scale_factor = max_resolution / max(current_width, current_height)
            new_width = int(current_width * scale_factor)
            new_height = int(current_height * scale_factor)
            
            # 使用高质量插值缩放
            image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
            print(f"🔍 分辨率优化: {current_width}x{current_height} → {new_width}x{new_height}")
        
        # 如果目标尺寸与当前尺寸不同，调整到目标尺寸
        if current_width != target_width or current_height != target_height:
            # 使用合适的插值方法
            if target_width < current_width or target_height < current_height:
                # 缩小使用AREA插值
                interpolation = cv2.INTER_AREA
            else:
                # 放大使用LANCZOS插值
                interpolation = cv2.INTER_LANCZOS4
            
            image = cv2.resize(image, (target_width, target_height), interpolation=interpolation)
            print(f"📏 尺寸调整: 调整到目标尺寸 {target_width}x{target_height}")
        
        return image
    
    def _optimize_color_depth(self, image: np.ndarray, parameters: Dict[str, Any]) -> np.ndarray:
        """颜色深度优化"""
        color_depth = parameters.get('color_depth', '8bit')  # 8bit, 16bit, 24bit
        
        if color_depth == '8bit':
            # 转换为8位RGB (每个通道8位)
            if image.dtype != np.uint8:
                # 归一化到0-255范围
                if image.max() <= 1.0:
                    image = (image * 255).astype(np.uint8)
                else:
                    image = np.clip(image, 0, 255).astype(np.uint8)
            print("🎨 颜色深度: 8位RGB")
            
        elif color_depth == '16bit':
            # 转换为16位
            if image.dtype != np.uint16:
                if image.max() <= 255:
                    image = (image * 257).astype(np.uint16)  # 255 * 257 = 65535
                else:
                    image = np.clip(image, 0, 65535).astype(np.uint16)
            print("🎨 颜色深度: 16位")
            
        # 默认保持原有深度或转换为8位
        return image
    
    def _simplify_colors(self, image: np.ndarray, parameters: Dict[str, Any]) -> np.ndarray:
        """颜色数量简化"""
        max_colors = parameters.get('max_colors', 64)  # 限制颜色数量
        simplify_colors = parameters.get('simplify_colors', True)
        
        if not simplify_colors or max_colors >= 256:
            return image
        
        # 将图像转换为PIL格式进行颜色量化
        pil_image = Image.fromarray(image)
        
        # 转换为P模式进行颜色量化
        quantized = pil_image.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)
        
        # 转回RGB模式
        quantized_rgb = quantized.convert('RGB')
        
        # 转回numpy数组
        result = np.array(quantized_rgb)
        
        print(f"🌈 颜色简化: 限制为 {max_colors} 种颜色")
        return result
    
    def _process_transparency(self, image: np.ndarray, parameters: Dict[str, Any]) -> np.ndarray:
        """处理图层和透明度"""
        remove_transparency = parameters.get('remove_transparency', True)
        background_color = parameters.get('background_color', (255, 255, 255))  # 白色背景
        
        # 如果图像有透明通道且需要移除透明度
        if len(image.shape) == 3 and image.shape[2] == 4 and remove_transparency:
            # 有Alpha通道，移除透明度
            alpha = image[:, :, 3] / 255.0
            rgb = image[:, :, :3]
            
            # 创建背景
            background = np.full(rgb.shape, background_color, dtype=np.uint8)
            
            # 混合前景和背景
            result = np.zeros_like(rgb)
            for i in range(3):
                result[:, :, i] = (alpha * rgb[:, :, i] + (1 - alpha) * background[:, :, i]).astype(np.uint8)
            
            print("🚫 透明度处理: 移除透明通道，使用白色背景")
            return result
        
        # 如果是3通道RGB，直接返回
        elif len(image.shape) == 3 and image.shape[2] == 3:
            return image
        
        # 如果是单通道，转换为3通道
        elif len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        return image
    
    def _optimize_content(self, image: np.ndarray, parameters: Dict[str, Any]) -> np.ndarray:
        """优化图像内容"""
        content_optimization = parameters.get('content_optimization', True)
        noise_reduction = parameters.get('noise_reduction', True)
        edge_smoothing = parameters.get('edge_smoothing', True)
        
        if not content_optimization:
            return image
        
        # 噪声减少
        if noise_reduction:
            # 使用双边滤波减少噪声同时保持边缘
            image = cv2.bilateralFilter(image, 5, 50, 50)
            print("🔧 内容优化: 噪声减少")
        
        # 边缘平滑
        if edge_smoothing:
            # 轻微的高斯模糊来平滑边缘
            kernel_size = 3
            image = cv2.GaussianBlur(image, (kernel_size, kernel_size), 0.5)
            print("🔧 内容优化: 边缘平滑")
        
        return image
    
    def save_optimized_image(self, image: np.ndarray, output_path: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """保存优化的图像"""
        format_type = parameters.get('format', 'png').lower()
        quality = parameters.get('quality', self.default_quality)
        remove_metadata = parameters.get('remove_metadata', True)
        
        # 转换为PIL图像
        pil_image = Image.fromarray(image)
        
        # 移除元数据
        if remove_metadata:
            # 创建一个新的图像对象，不包含元数据
            clean_image = Image.new(pil_image.mode, pil_image.size)
            clean_image.putdata(list(pil_image.getdata()))
            pil_image = clean_image
            print("🧹 元数据清理: 移除不必要的元数据")
        
        # 根据格式保存
        if format_type == 'png':
            # PNG格式优化
            pil_image.save(
                output_path,
                'PNG',
                optimize=True,
                compress_level=self.png_compression_level
            )
            print(f"💾 PNG保存: 压缩级别 {self.png_compression_level}")
            
        elif format_type == 'jpg' or format_type == 'jpeg':
            # JPEG格式优化
            # 如果有透明通道，转换为RGB
            if pil_image.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', pil_image.size, (255, 255, 255))
                background.paste(pil_image, mask=pil_image.split()[-1] if pil_image.mode == 'RGBA' else None)
                pil_image = background
            
            pil_image.save(
                output_path,
                'JPEG',
                quality=quality,
                optimize=True,
                progressive=True
            )
            print(f"💾 JPEG保存: 质量 {quality}")
            
        elif format_type == 'bmp':
            # BMP格式（无压缩）
            pil_image.save(output_path, 'BMP')
            print("💾 BMP保存: 无压缩格式")
            
        else:
            # 默认PNG
            pil_image.save(output_path, 'PNG', optimize=True)
            print("💾 默认保存: PNG格式")
        
        # 获取文件信息
        file_size = os.path.getsize(output_path)
        
        return {
            'file_path': output_path,
            'file_size': file_size,
            'file_size_mb': file_size / (1024 * 1024),
            'format': format_type,
            'dimensions': image.shape[:2]
        }
    
    def _generate_optimization_info(self, original: np.ndarray, optimized: np.ndarray, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """生成优化信息"""
        original_pixels = original.shape[0] * original.shape[1]
        optimized_pixels = optimized.shape[0] * optimized.shape[1]
        
        # 计算压缩比
        compression_ratio = original_pixels / optimized_pixels if optimized_pixels > 0 else 1.0
        
        # 估算内存使用
        original_memory = original.nbytes
        optimized_memory = optimized.nbytes
        memory_reduction = (1 - optimized_memory / original_memory) * 100 if original_memory > 0 else 0
        
        # 收集应用的优化
        applied_optimizations = []
        
        if parameters.get('target_width') or parameters.get('target_height'):
            applied_optimizations.append('分辨率控制')
        
        if parameters.get('color_depth'):
            applied_optimizations.append('颜色深度优化')
            
        if parameters.get('max_colors'):
            applied_optimizations.append('颜色简化')
            
        if parameters.get('remove_transparency'):
            applied_optimizations.append('透明度处理')
            
        if parameters.get('noise_reduction', True):
            applied_optimizations.append('噪声减少')
            
        if parameters.get('edge_smoothing'):
            applied_optimizations.append('边缘平滑')
        
        # 计算文件大小（估算）
        if len(optimized.shape) == 3:
            estimated_size = optimized.shape[0] * optimized.shape[1] * optimized.shape[2]
        else:
            estimated_size = optimized.shape[0] * optimized.shape[1]
        
        # 转换为KB
        estimated_size_kb = estimated_size / 1024
        
        return {
            'original_dimensions': original.shape,
            'optimized_dimensions': optimized.shape,
            'compression_ratio': compression_ratio,
            'memory_reduction_percent': memory_reduction,
            'estimated_file_size_kb': estimated_size_kb,
            'applied_optimizations': applied_optimizations,
            'optimization_applied': {
                'resolution_control': parameters.get('target_width') is not None,
                'color_depth_optimization': parameters.get('color_depth') is not None,
                'color_simplification': parameters.get('max_colors') is not None,
                'transparency_processing': parameters.get('remove_transparency', False),
                'content_optimization': parameters.get('noise_reduction', True)
            }
        }
    
    def estimate_file_size(self, image: np.ndarray, format_type: str = 'png') -> Dict[str, float]:
        """估算文件大小"""
        height, width = image.shape[:2]
        channels = image.shape[2] if len(image.shape) == 3 else 1
        
        # 基础像素数据大小
        base_size = height * width * channels
        
        if format_type.lower() == 'bmp':
            # BMP无压缩
            estimated_size = base_size + 54  # BMP头部
        elif format_type.lower() in ['jpg', 'jpeg']:
            # JPEG压缩比约为10:1到20:1
            estimated_size = base_size / 15
        elif format_type.lower() == 'png':
            # PNG压缩比约为2:1到5:1
            estimated_size = base_size / 3
        else:
            estimated_size = base_size
        
        return {
            'estimated_bytes': estimated_size,
            'estimated_kb': estimated_size / 1024,
            'estimated_mb': estimated_size / (1024 * 1024)
        }

def create_optimization_preset(preset_name: str) -> Dict[str, Any]:
    """创建优化预设"""
    presets = {
        'web_optimized': {
            'max_resolution': 800,
            'color_depth': '8bit',
            'max_colors': 64,
            'simplify_colors': True,
            'remove_transparency': True,
            'content_optimization': True,
            'noise_reduction': True,
            'edge_smoothing': True,
            'remove_metadata': True,
            'format': 'png',
            'quality': 80
        },
        'print_quality': {
            'max_resolution': 2000,
            'color_depth': '8bit',
            'max_colors': 128,
            'simplify_colors': False,
            'remove_transparency': False,
            'content_optimization': False,
            'noise_reduction': False,
            'edge_smoothing': False,
            'remove_metadata': True,
            'format': 'png',
            'quality': 95
        },
        'small_file': {
            'max_resolution': 400,
            'color_depth': '8bit',
            'max_colors': 32,
            'simplify_colors': True,
            'remove_transparency': True,
            'content_optimization': True,
            'noise_reduction': True,
            'edge_smoothing': True,
            'remove_metadata': True,
            'format': 'jpg',
            'quality': 70
        },
        'pattern_knitting': {
            'max_resolution': 600,
            'color_depth': '8bit',
            'max_colors': 16,  # 编织机通常支持有限颜色
            'simplify_colors': True,
            'remove_transparency': True,
            'content_optimization': True,
            'noise_reduction': True,
            'edge_smoothing': False,  # 保持清晰边缘
            'remove_metadata': True,
            'format': 'bmp',  # 编织机常用格式
            'quality': 100
        }
    }
    
    return presets.get(preset_name, presets['web_optimized'])
