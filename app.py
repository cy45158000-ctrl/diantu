from flask import Flask, request, render_template, send_file, jsonify, redirect, url_for, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
from src.image_processor.analyzer import ImageAnalyzer
from src.image_processor.enhanced_analyzer import EnhancedImageAnalyzer
from src.pattern_generator.generator import PatternGenerator
from src.pattern_generator.high_quality_generator import HighQualityPatternGenerator
from src.pattern_generator.pattern_visualizer import PatternVisualizer
from src.file_converter.converter import FileConverter
import uuid
import numpy as np
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)

def convert_numpy_to_json(obj):
    """递归转换NumPy数组为普通Python类型以便JSON序列化"""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_numpy_to_json(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_to_json(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(convert_numpy_to_json(item) for item in obj)
    else:
        return obj

app = Flask(__name__)
CORS(app)  # 启用CORS支持
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 确保上传和输出目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# 允许的文件类型
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/favicon.ico')
def favicon():
    """提供favicon图标"""
    try:
        return send_from_directory(os.path.join(app.root_path, 'static'),
                                   'favicon.ico', mimetype='image/vnd.microsoft.icon')
    except:
        # 如果没有favicon文件，返回404
        return '', 404

@app.route('/test_transparent.html')
def test_transparent():
    """测试透明背景功能的页面"""
    return send_from_directory('.', 'test_transparent.html')

@app.route('/test_connection')
def test_connection():
    """测试连接端点"""
    return jsonify({'success': True, 'message': '连接正常', 'timestamp': datetime.now().isoformat()})

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    if 'file' not in request.files:
        return jsonify({'error': '没有选择文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    if file and allowed_file(file.filename):
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_extension = filename.rsplit('.', 1)[1].lower()
        new_filename = f"{file_id}.{file_extension}"
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'file_id': file_id,
            'filename': filename,
            'filepath': filepath
        })
    
    return jsonify({'error': '不支持的文件格式'}), 400

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """分析图像并生成预览"""
    # 添加详细的调试日志
    app.logger.info("收到分析请求")
    
    data = request.get_json()
    app.logger.info(f"请求数据: {data}")
    
    file_id = data.get('file_id')
    parameters = data.get('parameters', {})
    
    app.logger.info(f"文件ID: {file_id}")
    app.logger.info(f"参数: {parameters}")
    
    if not file_id:
        app.logger.error("缺少文件ID")
        return jsonify({'error': '缺少文件ID'}), 400
    
    # 查找上传的文件
    uploaded_files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if f.startswith(file_id)]
    app.logger.info(f"找到的文件: {uploaded_files}")
    
    if not uploaded_files:
        app.logger.error(f"文件不存在: {file_id}")
        return jsonify({'error': '文件不存在'}), 404
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], uploaded_files[0])
    app.logger.info(f"文件路径: {filepath}")
    
    try:
        # 获取质量设置
        quality_mode = parameters.get('quality_mode', 'standard')  # standard/high/ultra/professional
        use_enhanced = quality_mode in ['high', 'ultra', 'professional']
        
        if use_enhanced:
            # 使用增强分析器
            analyzer = EnhancedImageAnalyzer()
            generator = HighQualityPatternGenerator()
            visualizer = PatternVisualizer()
            
            # 增强图像分析
            analysis_result = analyzer.analyze_image_enhanced(filepath, parameters)
            
            # 生成高质量模式
            pattern_result = generator.generate_high_quality_pattern(analysis_result, parameters)
            
            # 生成高质量预览
            previews = visualizer.create_high_quality_preview(pattern_result, 'detailed')
        else:
            # 使用标准处理器
            analyzer = ImageAnalyzer()
            generator = PatternGenerator()
            
            # 分析图像
            analysis_result = analyzer.analyze_image(filepath, parameters)
            
            # 生成点阵模式
            pattern_result = generator.generate_pattern(analysis_result, parameters)
            
            # 创建基础预览
            previews = {'grid_preview': ''}  # 基础预览功能
        
        # 保存预览图像
        preview_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{file_id}_preview.png")
        
        if use_enhanced:
            # 保存增强预览
            if 'grid_preview' in previews and previews['grid_preview']:
                # 这里可以保存base64图像到文件，但暂时简化处理
                pass
        else:
            generator.save_preview(pattern_result, preview_path)
        
        # 将NumPy数组转换为列表以便JSON序列化
        serializable_analysis = convert_numpy_to_json(analysis_result)
        serializable_pattern = convert_numpy_to_json(pattern_result)
        
        # 添加预览数据和质量信息
        response_data = {
            'success': True,
            'analysis': serializable_analysis,
            'pattern': serializable_pattern,
            'quality_mode': quality_mode,
            'preview_url': url_for('get_file', filename=f"{file_id}_preview.png")
        }
        
        # 如果使用增强模式，添加额外信息
        if use_enhanced:
            response_data.update({
                'quality_assessment': pattern_result.get('quality_assessment', {}),
                'complexity_analysis': pattern_result.get('pattern_complexity', {}),
                'difficulty_rating': pattern_result.get('knitting_difficulty', {}),
                'enhanced_previews': previews
            })
            
            # 添加袜子检测结果
            if 'sock_detection' in analysis_result:
                sock_info = analysis_result['sock_detection']
                response_data['sock_detection'] = {
                    'is_sock': sock_info.get('is_sock', False),
                    'confidence': sock_info.get('confidence', 0.0),
                    'detection_method': sock_info.get('detection_method', 'unknown'),
                    'processing_mode': sock_info.get('processing_mode', '完整图像处理')
                }
        
        return jsonify(response_data)
        
    except Exception as e:
        # 详细的错误日志记录
        app.logger.error(f"Analysis error for file {file_id}: {str(e)}")
        app.logger.error(f"Error type: {type(e).__name__}")
        app.logger.error(f"Parameters: {parameters}")
        
        # 返回详细错误信息
        error_details = {
            'error': f'分析失败: {str(e)}',
            'error_type': type(e).__name__,
            'file_id': file_id
        }
        
        return jsonify(error_details), 500

@app.route('/convert', methods=['POST'])
def convert_pattern():
    """转换模式为机器格式"""
    data = request.get_json()
    file_id = data.get('file_id')
    format_type = data.get('format', 'bmp')
    parameters = data.get('parameters', {})
    
    if not file_id:
        return jsonify({'error': '缺少文件ID'}), 400
    
    try:
        # 重新生成模式（如果需要）
        uploaded_files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if f.startswith(file_id)]
        if not uploaded_files:
            return jsonify({'error': '原始文件不存在'}), 404
        
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], uploaded_files[0])
        
        analyzer = ImageAnalyzer()
        generator = PatternGenerator()
        converter = FileConverter()
        
        # 重新分析和生成
        analysis_result = analyzer.analyze_image(filepath, parameters)
        pattern_result = generator.generate_pattern(analysis_result, parameters)
        
        # 转换为指定格式
        output_filename = f"{file_id}_pattern.{format_type}"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        converter.convert(pattern_result, output_path, format_type, parameters)
        
        return jsonify({
            'success': True,
            'download_url': url_for('download_file', filename=output_filename)
        })
        
    except Exception as e:
        return jsonify({'error': f'转换失败: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """下载文件"""
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': '文件不存在'}), 404

@app.route('/preview/<filename>')
def get_file(filename):
    """获取预览文件"""
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path)
    return jsonify({'error': '文件不存在'}), 404

@app.route('/api/supported_formats')
def get_supported_formats():
    """获取支持的输出格式"""
    return jsonify({
        'input_formats': list(ALLOWED_EXTENSIONS),
        'output_formats': ['bmp', 'pas', 'dat', 'csv']
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
