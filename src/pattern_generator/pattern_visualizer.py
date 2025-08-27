import numpy as np
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import ListedColormap
import matplotlib.font_manager as fm
from PIL import Image, ImageDraw, ImageFont
import cv2
from typing import Dict, List, Tuple, Any
import io
import base64
import platform

# 设置中文字体
def setup_chinese_font():
    """设置中文字体"""
    try:
        if platform.system() == 'Windows':
            # Windows系统使用微软雅黑
            plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
        elif platform.system() == 'Darwin':  # macOS
            plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Hiragino Sans GB']
        else:  # Linux
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Liberation Sans']
        
        plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    except Exception:
        # 如果设置字体失败，使用英文
        plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

class PatternVisualizer:
    """高质量图案可视化器"""
    
    def __init__(self):
        self.dpi = 300  # 高分辨率输出
        self.stitch_size = 0.1  # 针目大小
        setup_chinese_font()  # 设置中文字体
        
    def create_high_quality_preview(self, pattern_data: Dict[str, Any], 
                                  preview_type: str = 'detailed') -> Dict[str, Any]:
        """
        创建高质量的图案预览
        
        Args:
            pattern_data: 图案数据
            preview_type: 预览类型 ('simple', 'detailed', 'realistic', 'chart')
        
        Returns:
            包含多种预览图的字典
        """
        dot_matrix = pattern_data['dot_matrix']
        color_mapping = pattern_data['color_mapping']
        
        previews = {}
        
        if preview_type in ['simple', 'detailed', 'realistic']:
            # 创建基础网格预览
            previews['grid_preview'] = self._create_grid_preview(dot_matrix, color_mapping)
            
            # 创建针目预览
            previews['stitch_preview'] = self._create_stitch_preview(dot_matrix, color_mapping)
            
        if preview_type in ['detailed', 'realistic']:
            # 创建3D效果预览
            previews['3d_preview'] = self._create_3d_effect_preview(dot_matrix, color_mapping)
            
            # 创建纹理预览
            previews['texture_preview'] = self._create_texture_preview(dot_matrix, color_mapping)
            
        if preview_type == 'realistic':
            # 创建真实针目预览
            previews['realistic_preview'] = self._create_realistic_knit_preview(dot_matrix, color_mapping)
            
        # 创建编织图表
        previews['chart_preview'] = self._create_knitting_chart(dot_matrix, color_mapping)
        
        # 创建颜色图例
        previews['color_legend'] = self._create_color_legend(color_mapping)
        
        # 创建统计图表
        previews['statistics_chart'] = self._create_statistics_visualization(pattern_data)
        
        return previews
    
    def _create_grid_preview(self, dot_matrix: np.ndarray, 
                           color_mapping: Dict[int, Dict]) -> str:
        """创建网格预览"""
        height, width = dot_matrix.shape
        
        # 创建颜色映射
        colors = []
        for i in range(len(color_mapping)):
            if i in color_mapping:
                rgb = np.array(color_mapping[i]['rgb']) / 255.0
                colors.append(rgb)
            else:
                colors.append([0.5, 0.5, 0.5])  # 默认灰色
        
        # 创建图形
        fig, ax = plt.subplots(figsize=(12, 8), dpi=self.dpi)
        
        # 显示图案
        im = ax.imshow(dot_matrix, cmap=ListedColormap(colors), 
                      interpolation='nearest', aspect='equal')
        
        # 添加网格线
        ax.set_xticks(np.arange(-0.5, width, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, height, 1), minor=True)
        ax.grid(which='minor', color='white', linestyle='-', linewidth=0.5, alpha=0.7)
        
        # 设置标题和标签
        ax.set_title('Knitting Pattern Grid Preview', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(f'Stitches (Total: {width})', fontsize=12)
        ax.set_ylabel(f'Rows (Total: {height})', fontsize=12)
        
        # 移除刻度
        ax.set_xticks([])
        ax.set_yticks([])
        
        # 调整布局
        plt.tight_layout()
        
        # 转换为base64字符串
        return self._fig_to_base64(fig)
    
    def _create_stitch_preview(self, dot_matrix: np.ndarray, 
                             color_mapping: Dict[int, Dict]) -> str:
        """创建针目预览"""
        height, width = dot_matrix.shape
        
        fig, ax = plt.subplots(figsize=(14, 10), dpi=self.dpi)
        
        # 创建针目效果
        for i in range(height):
            for j in range(width):
                color_id = dot_matrix[i, j]
                if color_id in color_mapping:
                    color = np.array(color_mapping[color_id]['rgb']) / 255.0
                else:
                    color = [0.5, 0.5, 0.5]
                
                # 绘制针目
                self._draw_stitch(ax, j, height - i - 1, color)
        
        # 设置坐标轴
        ax.set_xlim(-0.5, width - 0.5)
        ax.set_ylim(-0.5, height - 0.5)
        ax.set_aspect('equal')
        
        # 设置标题
        ax.set_title('Stitch Effect Preview', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Stitches', fontsize=12)
        ax.set_ylabel('Rows', fontsize=12)
        
        # 移除刻度
        ax.set_xticks([])
        ax.set_yticks([])
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _draw_stitch(self, ax, x: float, y: float, color: List[float]):
        """绘制单个针目"""
        # 创建椭圆形针目
        ellipse = patches.Ellipse((x, y), 0.8, 0.6, 
                                angle=0, facecolor=color, 
                                edgecolor='darkgray', linewidth=0.5)
        ax.add_patch(ellipse)
        
        # 添加针目纹理
        inner_ellipse = patches.Ellipse((x, y), 0.6, 0.4, 
                                      angle=0, facecolor='white', 
                                      alpha=0.3)
        ax.add_patch(inner_ellipse)
    
    def _create_3d_effect_preview(self, dot_matrix: np.ndarray, 
                                color_mapping: Dict[int, Dict]) -> str:
        """创建3D效果预览"""
        height, width = dot_matrix.shape
        
        fig = plt.figure(figsize=(12, 8), dpi=self.dpi)
        ax = fig.add_subplot(111, projection='3d')
        
        # 创建3D数据
        x = np.arange(width)
        y = np.arange(height)
        X, Y = np.meshgrid(x, y)
        
        # 添加高度变化以模拟编织纹理
        Z = np.sin(X * 0.5) * 0.1 + np.cos(Y * 0.3) * 0.1
        
        # 创建颜色数组
        colors = np.zeros((height, width, 3))
        for i in range(height):
            for j in range(width):
                color_id = dot_matrix[i, j]
                if color_id in color_mapping:
                    colors[i, j] = np.array(color_mapping[color_id]['rgb']) / 255.0
                else:
                    colors[i, j] = [0.5, 0.5, 0.5]
        
        # 绘制3D表面
        surf = ax.plot_surface(X, Y, Z, facecolors=colors, 
                             alpha=0.9, linewidth=0, antialiased=True)
        
        # 设置视角和标签
        ax.set_title('3D Knitting Effect Preview', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Stitches')
        ax.set_ylabel('Rows')
        ax.set_zlabel('Texture Height')
        
        # 设置视角
        ax.view_init(elev=30, azim=45)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_texture_preview(self, dot_matrix: np.ndarray, 
                              color_mapping: Dict[int, Dict]) -> str:
        """创建纹理预览"""
        height, width = dot_matrix.shape
        
        # 创建纹理图像
        texture_image = np.zeros((height * 4, width * 4, 3), dtype=np.uint8)
        
        for i in range(height):
            for j in range(width):
                color_id = dot_matrix[i, j]
                if color_id in color_mapping:
                    base_color = color_mapping[color_id]['rgb']
                else:
                    base_color = [128, 128, 128]
                
                # 创建针目纹理
                stitch_texture = self._create_stitch_texture(base_color)
                
                # 放置纹理
                y_start, y_end = i * 4, (i + 1) * 4
                x_start, x_end = j * 4, (j + 1) * 4
                texture_image[y_start:y_end, x_start:x_end] = stitch_texture
        
        # 显示纹理
        fig, ax = plt.subplots(figsize=(12, 8), dpi=self.dpi)
        ax.imshow(texture_image)
        ax.set_title('Knitting Texture Preview', fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_stitch_texture(self, base_color: List[int]) -> np.ndarray:
        """创建单个针目的纹理"""
        texture = np.zeros((4, 4, 3), dtype=np.uint8)
        
        # 基础颜色
        texture[:, :] = base_color
        
        # 添加高光和阴影
        highlight = np.array(base_color) * 1.2
        highlight = np.clip(highlight, 0, 255).astype(np.uint8)
        
        shadow = np.array(base_color) * 0.8
        shadow = np.clip(shadow, 0, 255).astype(np.uint8)
        
        # 创建针目模式
        texture[0:2, 1:3] = highlight  # 顶部高光
        texture[2:4, 0:2] = shadow     # 底部阴影
        texture[1:3, 0] = shadow       # 左侧阴影
        texture[1:3, 3] = highlight    # 右侧高光
        
        return texture
    
    def _create_realistic_knit_preview(self, dot_matrix: np.ndarray, 
                                     color_mapping: Dict[int, Dict]) -> str:
        """创建真实针目预览"""
        height, width = dot_matrix.shape
        scale = 8  # 每个针目的像素大小
        
        # 创建高分辨率图像
        img_height, img_width = height * scale, width * scale
        realistic_image = np.zeros((img_height, img_width, 3), dtype=np.uint8)
        
        for i in range(height):
            for j in range(width):
                color_id = dot_matrix[i, j]
                if color_id in color_mapping:
                    base_color = color_mapping[color_id]['rgb']
                else:
                    base_color = [128, 128, 128]
                
                # 创建真实针目
                stitch = self._create_realistic_stitch(base_color, scale)
                
                # 放置针目
                y_start = i * scale
                x_start = j * scale
                realistic_image[y_start:y_start+scale, x_start:x_start+scale] = stitch
        
        # 添加整体编织纹理效果
        realistic_image = self._add_knit_texture_effect(realistic_image)
        
        # 显示图像
        fig, ax = plt.subplots(figsize=(12, 8), dpi=self.dpi)
        ax.imshow(realistic_image)
        ax.set_title('Realistic Knitting Preview', fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_realistic_stitch(self, base_color: List[int], size: int) -> np.ndarray:
        """创建真实的针目图案"""
        stitch = np.zeros((size, size, 3), dtype=np.uint8)
        center = size // 2
        
        # 创建圆形基础
        for i in range(size):
            for j in range(size):
                dist = np.sqrt((i - center)**2 + (j - center)**2)
                if dist < center:
                    # 根据距离调整颜色
                    brightness = 1.0 - (dist / center) * 0.3
                    color = np.array(base_color) * brightness
                    stitch[i, j] = np.clip(color, 0, 255)
                else:
                    stitch[i, j] = np.array(base_color) * 0.5
        
        # 添加针目纹理
        for i in range(1, size-1, 2):
            stitch[i, :] = np.array(base_color) * 1.1
            stitch[i, :] = np.clip(stitch[i, :], 0, 255)
        
        return stitch
    
    def _add_knit_texture_effect(self, image: np.ndarray) -> np.ndarray:
        """添加编织纹理效果"""
        # 添加轻微的噪声
        noise = np.random.normal(0, 5, image.shape).astype(np.int16)
        textured = image.astype(np.int16) + noise
        textured = np.clip(textured, 0, 255).astype(np.uint8)
        
        # 添加轻微的模糊以模拟纱线质感
        textured = cv2.GaussianBlur(textured, (3, 3), 0.5)
        
        return textured
    
    def _create_knitting_chart(self, dot_matrix: np.ndarray, 
                             color_mapping: Dict[int, Dict]) -> str:
        """创建编织图表"""
        height, width = dot_matrix.shape
        
        fig, ax = plt.subplots(figsize=(14, 10), dpi=self.dpi)
        
        # 创建网格
        for i in range(height + 1):
            ax.axhline(y=i-0.5, color='black', linewidth=0.5)
        for j in range(width + 1):
            ax.axvline(x=j-0.5, color='black', linewidth=0.5)
        
        # 填充颜色并添加符号
        for i in range(height):
            for j in range(width):
                color_id = dot_matrix[i, j]
                if color_id in color_mapping:
                    color = np.array(color_mapping[color_id]['rgb']) / 255.0
                    # 翻转y轴以匹配编织图表惯例
                    rect = patches.Rectangle((j-0.5, height-i-1.5), 1, 1, 
                                           facecolor=color, alpha=0.7,
                                           edgecolor='black', linewidth=0.5)
                    ax.add_patch(rect)
                    
                    # 添加颜色标识
                    ax.text(j, height-i-1, str(color_id), 
                           ha='center', va='center', fontsize=8, fontweight='bold')
        
        # 设置坐标轴
        ax.set_xlim(-0.5, width-0.5)
        ax.set_ylim(-0.5, height-0.5)
        ax.set_aspect('equal')
        
        # 添加行号和列号
        ax.set_xticks(range(0, width, 5))
        ax.set_yticks(range(0, height, 5))
        ax.set_xticklabels([str(i+1) for i in range(0, width, 5)])
        ax.set_yticklabels([str(height-i) for i in range(0, height, 5)])
        
        ax.set_title('Knitting Chart', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Stitches', fontsize=12)
        ax.set_ylabel('Rows', fontsize=12)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_color_legend(self, color_mapping: Dict[int, Dict]) -> str:
        """创建颜色图例"""
        num_colors = len(color_mapping)
        
        fig, ax = plt.subplots(figsize=(10, max(6, num_colors * 0.8)), dpi=self.dpi)
        
        y_positions = np.arange(num_colors)
        
        for i, (color_id, color_info) in enumerate(color_mapping.items()):
            # 颜色方块
            color = np.array(color_info['rgb']) / 255.0
            rect = patches.Rectangle((0, i), 1, 0.8, facecolor=color, 
                                   edgecolor='black', linewidth=1)
            ax.add_patch(rect)
            
            # 颜色信息
            info_text = f"颜色 {color_id}: {color_info['hex']}\n"
            info_text += f"占比: {color_info['proportion']:.1%}\n"
            info_text += f"预估用量: {color_info.get('yarn_weight_grams', 0):.1f}g"
            
            ax.text(1.2, i + 0.4, info_text, va='center', fontsize=10)
        
        ax.set_xlim(0, 6)
        ax.set_ylim(-0.5, num_colors - 0.5)
        ax.set_title('Color Legend and Yarn Information', fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _create_statistics_visualization(self, pattern_data: Dict[str, Any]) -> str:
        """创建统计可视化"""
        stats = pattern_data.get('statistics', {})
        color_dist = stats.get('color_distribution', {})
        
        if not color_dist:
            return ""
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10), dpi=self.dpi)
        
        # 1. 颜色分布饼图
        colors = []
        percentages = []
        labels = []
        
        for color_id, info in color_dist.items():
            colors.append(pattern_data['color_mapping'][color_id]['hex'])
            percentages.append(info['percentage'])
            labels.append(f"颜色{color_id}")
        
        ax1.pie(percentages, labels=labels, colors=colors, autopct='%1.1f%%')
        ax1.set_title('颜色分布', fontweight='bold')
        
        # 2. 纱线用量柱状图
        color_ids = list(color_dist.keys())
        weights = [color_dist[cid]['yarn_weight_grams'] for cid in color_ids]
        bar_colors = [pattern_data['color_mapping'][cid]['hex'] for cid in color_ids]
        
        bars = ax2.bar([f"颜色{cid}" for cid in color_ids], weights, color=bar_colors)
        ax2.set_title('纱线用量 (克)', fontweight='bold')
        ax2.set_ylabel('重量 (g)')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. 复杂度指标
        complexity = stats.get('complexity_metrics', {})
        if complexity:
            metrics = list(complexity.keys())
            values = list(complexity.values())
            
            ax3.barh(metrics, values, color='lightblue')
            ax3.set_title('复杂度指标', fontweight='bold')
            ax3.set_xlim(0, 1)
        
        # 4. 难度评估雷达图
        difficulty = pattern_data.get('knitting_difficulty', {})
        factors = difficulty.get('difficulty_factors', {})
        
        if factors:
            categories = list(factors.keys())
            values = list(factors.values())
            
            # 创建雷达图
            angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False)
            values += values[:1]  # 闭合图形
            angles = np.concatenate((angles, [angles[0]]))
            
            ax4.plot(angles, values, 'o-', linewidth=2, color='red')
            ax4.fill(angles, values, alpha=0.25, color='red')
            ax4.set_xticks(angles[:-1])
            ax4.set_xticklabels(categories)
            ax4.set_ylim(0, max(values) * 1.1)
            ax4.set_title('难度因子雷达图', fontweight='bold')
            ax4.grid(True)
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig) -> str:
        """将matplotlib图形转换为base64字符串"""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=self.dpi, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        buffer.seek(0)
        
        # 转换为base64
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        plt.close(fig)  # 关闭图形以释放内存
        buffer.close()
        
        return f"data:image/png;base64,{image_base64}"
    
    def create_pattern_preview_html(self, pattern_data: Dict[str, Any]) -> str:
        """创建完整的HTML预览页面"""
        previews = self.create_high_quality_preview(pattern_data, 'detailed')
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>编织图案预览</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .preview-container { margin-bottom: 30px; }
                .preview-title { font-size: 18px; font-weight: bold; margin-bottom: 10px; }
                .preview-image { max-width: 100%; height: auto; border: 1px solid #ddd; }
                .stats-container { background: #f5f5f5; padding: 15px; border-radius: 5px; }
                .color-info { display: inline-block; margin: 5px; padding: 5px; border: 1px solid #ccc; }
            </style>
        </head>
        <body>
            <h1>编织图案高质量预览</h1>
            
            <div class="preview-container">
                <div class="preview-title">网格预览</div>
                <img src="{grid_preview}" class="preview-image" alt="网格预览">
            </div>
            
            <div class="preview-container">
                <div class="preview-title">针目效果预览</div>
                <img src="{stitch_preview}" class="preview-image" alt="针目预览">
            </div>
            
            <div class="preview-container">
                <div class="preview-title">编织图表</div>
                <img src="{chart_preview}" class="preview-image" alt="编织图表">
            </div>
            
            <div class="preview-container">
                <div class="preview-title">颜色图例</div>
                <img src="{color_legend}" class="preview-image" alt="颜色图例">
            </div>
            
            <div class="preview-container">
                <div class="preview-title">统计信息</div>
                <img src="{statistics_chart}" class="preview-image" alt="统计图表">
            </div>
            
            <div class="stats-container">
                <h3>图案信息</h3>
                <p><strong>尺寸:</strong> {width} × {height} 针</p>
                <p><strong>总针数:</strong> {total_stitches}</p>
                <p><strong>预估编织时间:</strong> {estimated_time} 小时</p>
                <p><strong>难度等级:</strong> {difficulty}</p>
                <p><strong>质量评级:</strong> {quality_grade}</p>
            </div>
        </body>
        </html>
        """.format(
            grid_preview=previews.get('grid_preview', ''),
            stitch_preview=previews.get('stitch_preview', ''),
            chart_preview=previews.get('chart_preview', ''),
            color_legend=previews.get('color_legend', ''),
            statistics_chart=previews.get('statistics_chart', ''),
            width=pattern_data['dimensions']['width'],
            height=pattern_data['dimensions']['height'],
            total_stitches=pattern_data['statistics']['total_stitches'],
            estimated_time=pattern_data['statistics']['estimated_total_time_hours'],
            difficulty=pattern_data['knitting_difficulty']['difficulty_level'],
            quality_grade=pattern_data['quality_assessment']['quality_grade']
        )
        
        return html_template
