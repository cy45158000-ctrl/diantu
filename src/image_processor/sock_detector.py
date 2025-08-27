import cv2
import numpy as np
from PIL import Image
from typing import Dict, List, Tuple, Any, Optional
import math
from sklearn.cluster import DBSCAN
from scipy import ndimage

class SockShapeDetector:
    """袜子形状检测器，用于识别图片中的袜子并提取图案"""
    
    def __init__(self):
        self.sock_templates = self._create_sock_templates()
        self.confidence_threshold = 0.7  # 提高阈值以减少误识别
        
    def detect_sock_shape(self, image_input) -> Dict[str, Any]:
        """
        检测图片中是否包含袜子形状
        
        Args:
            image_input: 输入图像，可以是文件路径(str)或图像数组(np.ndarray)
            
        Returns:
            检测结果字典
        """
        # 处理输入：如果是路径，加载图像
        if isinstance(image_input, str):
            # 从文件路径加载图像
            image = cv2.imread(image_input)
            if image is None:
                raise ValueError(f"无法加载图像: {image_input}")
            # OpenCV加载的图像是BGR格式，转换为RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            # 假设输入已经是RGB格式的numpy数组
            image = image_input
        
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        height, width = gray.shape
        
        # 多种检测方法
        contour_result = self._detect_by_contour(gray)
        template_result = self._detect_by_template(gray)
        shape_result = self._detect_by_shape_analysis(gray)
        
        # 综合评估
        sock_confidence = self._calculate_overall_confidence(
            contour_result, template_result, shape_result
        )
        
        is_sock = sock_confidence > self.confidence_threshold
        
        # 确定最佳检测方法
        best_method = 'contour'
        best_score = contour_result.get('confidence', 0)
        
        if template_result.get('confidence', 0) > best_score:
            best_method = 'template'
            best_score = template_result.get('confidence', 0)
        
        if shape_result.get('confidence', 0) > best_score:
            best_method = 'shape_analysis'
            best_score = shape_result.get('confidence', 0)
        
        result = {
            'is_sock': is_sock,
            'confidence': sock_confidence,
            'detection_method': best_method,
            'detection_details': {
                'contour': contour_result,
                'template': template_result,
                'shape_analysis': shape_result
            }
        }
        
        if is_sock:
            # 如果检测到袜子，提取袜子区域
            sock_region = self._extract_best_sock_region(image, contour_result, template_result, shape_result)
            result['sock_region'] = sock_region
        
        return result
    
    def _detect_by_contour(self, gray: np.ndarray) -> Dict[str, Any]:
        """基于轮廓的袜子检测"""
        # 预处理：增强对比度和边缘
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # 边缘检测
        edges = cv2.Canny(enhanced, 30, 100)
        
        # 形态学操作连接断开的边缘
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edges_closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges_closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        sock_candidates = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 1000:  # 过滤太小的轮廓
                continue
                
            # 分析轮廓特征
            features = self._analyze_contour_features(contour)
            sock_score = self._score_sock_likelihood(features)
            
            if sock_score > 0.3:
                sock_candidates.append({
                    'contour': contour,
                    'features': features,
                    'score': sock_score,
                    'area': area
                })
        
        # 选择最佳候选
        if sock_candidates:
            best_candidate = max(sock_candidates, key=lambda x: x['score'])
            return {
                'detected': True,
                'confidence': best_candidate['score'],
                'best_contour': best_candidate['contour'],
                'all_candidates': sock_candidates
            }
        else:
            return {
                'detected': False,
                'confidence': 0.0,
                'best_contour': None,
                'all_candidates': []
            }
    
    def _detect_by_template(self, gray: np.ndarray) -> Dict[str, Any]:
        """基于模板匹配的袜子检测"""
        best_match = 0.0
        best_template = None
        best_location = None
        
        for template_name, template in self.sock_templates.items():
            # 多尺度模板匹配
            for scale in [0.5, 0.7, 1.0, 1.3, 1.5]:
                # 调整模板尺寸
                new_width = int(template.shape[1] * scale)
                new_height = int(template.shape[0] * scale)
                
                if new_width > gray.shape[1] or new_height > gray.shape[0]:
                    continue
                    
                scaled_template = cv2.resize(template, (new_width, new_height))
                
                # 模板匹配
                result = cv2.matchTemplate(gray, scaled_template, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(result)
                
                if max_val > best_match:
                    best_match = max_val
                    best_template = template_name
                    best_location = max_loc
        
        return {
            'detected': best_match > 0.4,
            'confidence': float(best_match),
            'best_template': best_template,
            'location': best_location
        }
    
    def _detect_by_shape_analysis(self, gray: np.ndarray) -> Dict[str, Any]:
        """基于形状分析的袜子检测"""
        # 使用阈值分割
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 查找连通组件
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)
        
        sock_features = []
        for i in range(1, num_labels):  # 跳过背景
            area = stats[i, cv2.CC_STAT_AREA]
            if area < 500:
                continue
                
            # 提取组件
            component_mask = (labels == i).astype(np.uint8) * 255
            
            # 分析形状特征
            features = self._analyze_shape_features(component_mask)
            sock_score = self._evaluate_sock_shape_features(features)
            
            sock_features.append({
                'component_id': i,
                'features': features,
                'score': sock_score,
                'area': area
            })
        
        if sock_features:
            best_match = max(sock_features, key=lambda x: x['score'])
            return {
                'detected': best_match['score'] > 0.4,
                'confidence': best_match['score'],
                'best_component': best_match,
                'all_components': sock_features
            }
        else:
            return {
                'detected': False,
                'confidence': 0.0,
                'best_component': None,
                'all_components': []
            }
    
    def _analyze_contour_features(self, contour: np.ndarray) -> Dict[str, float]:
        """分析轮廓特征"""
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        
        # 边界框
        x, y, w, h = cv2.boundingRect(contour)
        rect_area = w * h
        
        # 最小外接椭圆
        if len(contour) >= 5:
            ellipse = cv2.fitEllipse(contour)
            ellipse_area = np.pi * ellipse[1][0] * ellipse[1][1] / 4
        else:
            ellipse_area = area
            
        # 凸包
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        
        # 计算特征
        features = {
            'area': float(area),
            'perimeter': float(perimeter),
            'aspect_ratio': float(h / w) if w > 0 else 0,
            'extent': float(area / rect_area) if rect_area > 0 else 0,
            'solidity': float(area / hull_area) if hull_area > 0 else 0,
            'circularity': float(4 * np.pi * area / (perimeter * perimeter)) if perimeter > 0 else 0,
            'ellipse_ratio': float(area / ellipse_area) if ellipse_area > 0 else 0
        }
        
        return features
    
    def _score_sock_likelihood(self, features: Dict[str, float]) -> float:
        """评估轮廓像袜子的可能性"""
        score = 0.0
        
        # 长宽比评估（袜子通常是长条形）
        aspect_ratio = features['aspect_ratio']
        if 1.5 <= aspect_ratio <= 4.0:
            score += 0.3
        elif 1.2 <= aspect_ratio <= 5.0:
            score += 0.2
        
        # 填充度评估（袜子形状相对规则）
        extent = features['extent']
        if 0.3 <= extent <= 0.8:
            score += 0.2
        
        # 实心度评估（袜子应该相对实心）
        solidity = features['solidity']
        if solidity >= 0.7:
            score += 0.2
        
        # 圆形度评估（袜子不应该太圆）
        circularity = features['circularity']
        if 0.1 <= circularity <= 0.6:
            score += 0.2
        
        # 椭圆拟合评估
        ellipse_ratio = features['ellipse_ratio']
        if 0.6 <= ellipse_ratio <= 1.0:
            score += 0.1
        
        return min(score, 1.0)
    
    def _analyze_shape_features(self, mask: np.ndarray) -> Dict[str, float]:
        """分析形状特征"""
        # 计算矩
        moments = cv2.moments(mask)
        
        # 中心矩
        hu_moments = cv2.HuMoments(moments).flatten()
        
        # 轮廓
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            contour_features = self._analyze_contour_features(largest_contour)
        else:
            contour_features = {}
        
        return {
            'hu_moments': hu_moments.tolist(),
            'contour_features': contour_features,
            'area': float(moments['m00']) if moments['m00'] > 0 else 0
        }
    
    def _evaluate_sock_shape_features(self, features: Dict[str, Any]) -> float:
        """评估形状特征像袜子的程度"""
        if 'contour_features' not in features or not features['contour_features']:
            return 0.0
            
        contour_score = self._score_sock_likelihood(features['contour_features'])
        
        # 基于Hu矩的形状相似性（可以预训练一些袜子形状的Hu矩）
        hu_score = 0.5  # 简化版本，实际可以用机器学习模型
        
        return (contour_score * 0.7 + hu_score * 0.3)
    
    def _calculate_overall_confidence(self, contour_result: Dict, 
                                    template_result: Dict, 
                                    shape_result: Dict) -> float:
        """计算综合置信度"""
        weights = {
            'contour': 0.4,
            'template': 0.3,
            'shape': 0.3
        }
        
        total_confidence = 0.0
        total_weight = 0.0
        
        if contour_result['detected']:
            total_confidence += contour_result['confidence'] * weights['contour']
            total_weight += weights['contour']
        
        if template_result['detected']:
            total_confidence += template_result['confidence'] * weights['template']
            total_weight += weights['template']
        
        if shape_result['detected']:
            total_confidence += shape_result['confidence'] * weights['shape']
            total_weight += weights['shape']
        
        if total_weight > 0:
            return total_confidence / total_weight
        else:
            return 0.0
    
    def _extract_sock_regions(self, image: np.ndarray, contour_result: Dict) -> List[Dict]:
        """提取袜子区域"""
        if not contour_result['detected'] or contour_result['best_contour'] is None:
            return []
        
        height, width = image.shape[:2]
        
        # 创建掩码
        mask = np.zeros((height, width), dtype=np.uint8)
        cv2.fillPoly(mask, [contour_result['best_contour']], 255)
        
        # 扩展掩码以确保完整包含图案
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (10, 10))
        mask_expanded = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel)
        
        # 提取边界框
        x, y, w, h = cv2.boundingRect(contour_result['best_contour'])
        
        # 提取袜子区域
        sock_region = image[y:y+h, x:x+w]
        sock_mask = mask_expanded[y:y+h, x:x+w]
        
        # 应用掩码，移除背景
        sock_pattern = cv2.bitwise_and(sock_region, sock_region, mask=sock_mask)
        
        return [{
            'region': sock_pattern,
            'mask': sock_mask,
            'bounding_box': [x, y, w, h],
            'original_region': sock_region,
            'pattern_area_ratio': float(np.sum(sock_mask > 0) / (w * h))
        }]
    
    def _create_sock_templates(self) -> Dict[str, np.ndarray]:
        """创建袜子模板"""
        templates = {}
        
        # 创建基本袜子形状模板
        # 长袜模板
        long_sock = np.zeros((100, 40), dtype=np.uint8)
        cv2.ellipse(long_sock, (20, 20), (15, 18), 0, 0, 360, 255, -1)  # 脚部
        cv2.rectangle(long_sock, (10, 35), (30, 95), 255, -1)  # 腿部
        templates['long_sock'] = long_sock
        
        # 短袜模板
        short_sock = np.zeros((60, 40), dtype=np.uint8)
        cv2.ellipse(short_sock, (20, 20), (15, 18), 0, 0, 360, 255, -1)  # 脚部
        cv2.rectangle(short_sock, (12, 35), (28, 55), 255, -1)  # 短腿部
        templates['short_sock'] = short_sock
        
        # 船袜模板
        boat_sock = np.zeros((40, 50), dtype=np.uint8)
        cv2.ellipse(boat_sock, (25, 20), (20, 15), 0, 0, 360, 255, -1)
        templates['boat_sock'] = boat_sock
        
        return templates

    def extract_pattern_from_sock(self, image: np.ndarray, sock_regions: List[Dict]) -> np.ndarray:
        """从袜子区域提取图案"""
        if not sock_regions:
            return image
        
        # 使用最大的袜子区域
        main_sock = max(sock_regions, key=lambda x: x['pattern_area_ratio'])
        
        # 获取图案区域
        pattern_region = main_sock['region']
        pattern_mask = main_sock['mask']
        
        # 移除纯色背景，保留图案
        pattern_enhanced = self._enhance_pattern_visibility(pattern_region, pattern_mask)
        
        return pattern_enhanced
    
    def _enhance_pattern_visibility(self, pattern_region: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """增强图案可见性"""
        # 转换为HSV以更好地分析颜色
        hsv = cv2.cvtColor(pattern_region, cv2.COLOR_RGB2HSV)
        
        # 增强饱和度以突出图案
        hsv[:,:,1] = cv2.multiply(hsv[:,:,1], 1.5)
        
        # 转换回RGB
        enhanced = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
        
        # 应用掩码
        result = cv2.bitwise_and(enhanced, enhanced, mask=mask)
        
        # 如果图案区域太小，进行放大
        height, width = result.shape[:2]
        if height < 100 or width < 100:
            scale_factor = max(100 / height, 100 / width)
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            result = cv2.resize(result, (new_width, new_height), interpolation=cv2.INTER_LANCZOS4)
        
        return result
    
    def _extract_best_sock_region(self, image: np.ndarray, contour_result: Dict, template_result: Dict, shape_result: Dict) -> Dict:
        """提取最佳袜子区域"""
        # 选择置信度最高的检测结果
        best_result = contour_result
        if template_result.get('confidence', 0) > best_result.get('confidence', 0):
            best_result = template_result
        if shape_result.get('confidence', 0) > best_result.get('confidence', 0):
            best_result = shape_result
        
        # 从最佳结果中提取边界框
        if 'bounding_box' in best_result:
            bbox = best_result['bounding_box']
        elif 'contours' in best_result and best_result['contours']:
            # 从轮廓计算边界框
            contour = best_result['contours'][0]
            x, y, w, h = cv2.boundingRect(contour)
            bbox = (x, y, w, h)
        else:
            # 默认使用整个图像
            h, w = image.shape[:2]
            bbox = (0, 0, w, h)
        
        sock_region = {
            'bbox': bbox,
            'confidence': best_result.get('confidence', 0),
            'source_method': 'auto_detection'
        }
        
        # 如果有轮廓信息，也添加进去
        if 'contours' in best_result and best_result['contours']:
            sock_region['contour'] = best_result['contours'][0]
        
        return sock_region
