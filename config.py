# 配置文件
import os

class Config:
    """应用配置"""
    
    # 基本配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-in-production'
    
    # 文件上传配置
    UPLOAD_FOLDER = 'uploads'
    OUTPUT_FOLDER = 'outputs'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 支持的文件格式
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}
    OUTPUT_FORMATS = {'bmp', 'pas', 'dat', 'csv', 'json', 'txt'}
    
    # 图像处理配置
    DEFAULT_PATTERN_WIDTH = 100
    DEFAULT_PATTERN_HEIGHT = 100
    DEFAULT_MAX_COLORS = 6
    MAX_PATTERN_SIZE = 500
    MIN_PATTERN_SIZE = 20
    
    # 编织机配置
    KNITTING_MACHINES = {
        'brother': {
            'name': 'Brother',
            'max_colors': 4,
            'max_width': 200,
            'file_formats': ['bmp', 'pas']
        },
        'silver_reed': {
            'name': 'Silver Reed',
            'max_colors': 6,
            'max_width': 250,
            'file_formats': ['dat', 'csv']
        },
        'generic': {
            'name': 'Generic',
            'max_colors': 12,
            'max_width': 300,
            'file_formats': ['bmp', 'csv', 'json', 'txt']
        }
    }
    
    # 算法参数
    KMEANS_INIT_ATTEMPTS = 10
    EDGE_DETECTION_THRESHOLD = (50, 150)
    MIN_CONTOUR_AREA = 100
    
    # 性能配置
    CACHE_TIMEOUT = 3600  # 1小时
    MAX_CONCURRENT_PROCESSES = 4

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False

# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
