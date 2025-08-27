// AI袜子设计转换工具 - JavaScript
// 版本: 2.0 - 图像优化增强版
// 日期: 2025-08-27
// 作者: AI Assistant

class SockDesignConverter {
    constructor() {
        this.currentFileId = null;
        this.analysisResult = null;
        this.patternResult = null;
        
        // 添加调试模式
        this.debugMode = window.location.search.includes('debug=true');
        
        this.initializeEventListeners();
        this.initializeDragAndDrop();
        
        if (this.debugMode) {
            console.log('SockDesignConverter initialized in debug mode');
        }
    }

    initializeEventListeners() {
        // 文件上传
        document.getElementById('uploadArea').addEventListener('click', () => {
            document.getElementById('fileInput').click();
        });

        document.getElementById('fileInput').addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.uploadFile(e.target.files[0]);
            }
        });

        // 参数控件
        document.getElementById('maxColors').addEventListener('input', (e) => {
            document.getElementById('maxColorsValue').textContent = e.target.value;
        });

        // 分析按钮
        document.getElementById('analyzeBtn').addEventListener('click', () => {
            this.analyzeImage();
        });

        // 转换按钮
        document.getElementById('convertBtn').addEventListener('click', () => {
            this.convertPattern();
        });
    }

    initializeDragAndDrop() {
        const uploadArea = document.getElementById('uploadArea');

        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.uploadFile(files[0]);
            }
        });
    }

    async uploadFile(file) {
        // 验证文件类型
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/gif'];
        if (!allowedTypes.includes(file.type)) {
            this.showToast('错误', '不支持的文件格式，请选择 JPG、PNG 或 BMP 文件', 'error');
            return;
        }

        // 验证文件大小 (16MB)
        if (file.size > 16 * 1024 * 1024) {
            this.showToast('错误', '文件大小不能超过 16MB', 'error');
            return;
        }

        this.showProgress(10, '正在上传文件...');

        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.currentFileId = result.file_id;
                this.showProgress(30, '文件上传成功');
                
                // 显示原图预览
                this.showOriginalPreview(file);
                
                // 显示参数面板
                document.getElementById('uploadStatus').style.display = 'block';
                document.getElementById('parameterPanel').style.display = 'block';
                
                this.showToast('成功', '文件上传成功！', 'success');
            } else {
                throw new Error(result.error || '上传失败');
            }
        } catch (error) {
            console.error('Upload error:', error);
            this.showToast('错误', `上传失败: ${error.message}`, 'error');
        } finally {
            this.hideProgress();
        }
    }

    showOriginalPreview(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const preview = document.getElementById('originalPreview');
            preview.innerHTML = `<img src="${e.target.result}" alt="原始图案" class="img-fluid">`;
        };
        reader.readAsDataURL(file);
    }

    async analyzeImage() {
        if (!this.currentFileId) {
            this.showToast('错误', '请先上传图片文件', 'error');
            return;
        }

        const qualityMode = document.getElementById('qualityMode').value;
        
        // 显示质量提示
        if (qualityMode !== 'standard') {
            document.getElementById('qualityInfo').style.display = 'block';
        }

        this.showProgress(40, '正在分析图像...');

        // 获取参数
        const parameters = {
            max_colors: parseInt(document.getElementById('maxColors').value),
            target_width: parseInt(document.getElementById('patternWidth').value),
            target_height: parseInt(document.getElementById('patternHeight').value),
            stitch_type: document.getElementById('stitchType').value,
            quality_mode: qualityMode,
            preserve_gradients: document.getElementById('preserveGradients').checked,
            organic_spacing: document.getElementById('organicSpacing').checked,
            detail_enhancement: document.getElementById('detailEnhancement').checked,
            pattern_width: parseInt(document.getElementById('patternWidth').value),
            pattern_height: parseInt(document.getElementById('patternHeight').value),
            quality_level: qualityMode,
            // 添加优化选项
            optimize_size: document.getElementById('optimizeSize')?.checked || false,
            remove_metadata: document.getElementById('removeMetadata')?.checked || false,
            simplify_colors: document.getElementById('simplifyColors')?.checked || false,
            remove_transparency: document.getElementById('removeTransparency')?.checked || false,
            // 添加新的袜子图案处理选项
            transparent_background: document.getElementById('transparentBackground')?.checked || false,
            pattern_only: document.getElementById('patternOnly')?.checked || false
        };

        // 调试输出参数
        console.log('Analysis parameters:', parameters);
        console.log('Current file ID:', this.currentFileId);

        try {
            // 创建带超时的fetch请求
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 120000); // 2分钟超时

            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    file_id: this.currentFileId,
                    parameters: parameters
                }),
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            // 检查响应状态
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const result = await response.json();

            if (result.success) {
                this.analysisResult = result.analysis;
                this.patternResult = result.pattern;
                
                this.showProgress(80, '分析完成，生成预览...');
                
                // 显示结果
                this.displayAnalysisResults(result);
                this.displayPatternPreview(result.preview_url);
                
                // 显示导出面板
                document.getElementById('exportPanel').style.display = 'block';
                
                this.showToast('成功', '图像分析完成！', 'success');
            } else {
                throw new Error(result.error || '分析失败');
            }
        } catch (error) {
            // 处理不同类型的错误
            let analysisErrorMessage = '分析失败';
            
            if (error.name === 'AbortError') {
                analysisErrorMessage = '请求超时，请重试';
            } else if (error.name === 'TypeError' && error.message.includes('NetworkError')) {
                analysisErrorMessage = '网络连接失败，请检查服务器状态';
            } else if (error.name === 'TypeError' && error.message.includes('fetch')) {
                analysisErrorMessage = '无法连接到服务器，请确保服务正在运行';
            } else if (error.message) {
                analysisErrorMessage = error.message;
            }

            // 详细的错误日志记录
            console.group('Analysis Error Details');
            console.error('Error type:', error.name);
            console.error('Error message:', error.message);
            console.error('Error stack:', error.stack);
            console.error('Request details:', {
                url: '/analyze',
                fileId: this.currentFileId,
                parameters: parameters
            });
            console.groupEnd();
            
            this.showToast('错误', analysisErrorMessage, 'error');
        } finally {
            this.hideProgress();
        }
    }

    displayAnalysisResults(result) {
        // 隐藏质量提示
        document.getElementById('qualityInfo').style.display = 'none';
        
        // 显示袜子检测结果
        if (result.sock_detection) {
            this.displaySockDetectionResult(result.sock_detection);
        }
        
        // 显示质量信息
        if (result.quality_assessment) {
            this.displayQualityAssessment(result.quality_assessment);
        }
        
        // 显示增强预览
        if (result.enhanced_previews) {
            this.displayEnhancedPreviews(result.enhanced_previews);
        }
        
        // 显示优化结果
        if (result.optimization_info) {
            this.displayOptimizationResults(result.optimization_info);
        }
        
        // 显示颜色分析
        this.displayColorPalette(result.analysis.color_analysis.palette);
        
        // 显示统计信息
        this.displayStatistics(result.pattern.statistics);
        
        // 显示编织说明
        this.displayKnittingInstructions(result.pattern.row_instructions);
        
        // 显示复杂度和难度信息
        if (result.complexity_analysis) {
            this.displayComplexityAnalysis(result.complexity_analysis);
        }
        
        if (result.difficulty_rating) {
            this.displayDifficultyRating(result.difficulty_rating);
        }
        
        // 显示分析结果区域
        document.getElementById('analysisResults').style.display = 'block';
        document.getElementById('knittingInstructions').style.display = 'block';
    }

    displayQualityAssessment(quality) {
        // 在结果区域添加质量评估
        const qualityDiv = document.createElement('div');
        qualityDiv.className = 'quality-assessment mb-3';
        qualityDiv.innerHTML = `
            <h6><i class="fas fa-star me-2"></i>质量评估</h6>
            <div class="row">
                <div class="col-md-6">
                    <div class="quality-metric">
                        <span class="metric-label">整体质量:</span>
                        <span class="metric-value badge bg-primary">${quality.quality_grade}</span>
                    </div>
                    <div class="quality-metric">
                        <span class="metric-label">分辨率评分:</span>
                        <span class="metric-value">${(quality.resolution_score * 100).toFixed(1)}%</span>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="quality-metric">
                        <span class="metric-label">颜色和谐度:</span>
                        <span class="metric-value">${(quality.color_harmony_score * 100).toFixed(1)}%</span>
                    </div>
                    <div class="quality-metric">
                        <span class="metric-label">细节保留度:</span>
                        <span class="metric-value">${(quality.detail_preservation_score * 100).toFixed(1)}%</span>
                    </div>
                </div>
            </div>
        `;
        
        // 插入到分析结果的开头
        const resultsDiv = document.getElementById('analysisResults');
        resultsDiv.insertBefore(qualityDiv, resultsDiv.firstChild);
    }

    displayOptimizationResults(optimization) {
        // 创建优化结果显示区域
        const optimizationDiv = document.createElement('div');
        optimizationDiv.className = 'optimization-results mb-3';
        optimizationDiv.innerHTML = `
            <h6><i class="fas fa-compress-arrows-alt me-2"></i>图像优化结果</h6>
            <div class="row">
                <div class="col-md-6">
                    <div class="optimization-metric">
                        <span class="metric-label">输出格式:</span>
                        <span class="metric-value badge bg-info">${optimization.output_format}</span>
                    </div>
                    <div class="optimization-metric">
                        <span class="metric-label">分辨率:</span>
                        <span class="metric-value">${optimization.resolution}</span>
                    </div>
                    <div class="optimization-metric">
                        <span class="metric-label">颜色深度:</span>
                        <span class="metric-value">${optimization.color_depth}</span>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="optimization-metric">
                        <span class="metric-label">文件大小:</span>
                        <span class="metric-value">${optimization.file_size}</span>
                    </div>
                    ${optimization.size_reduction ? 
                        `<div class="optimization-metric">
                            <span class="metric-label">尺寸减少:</span>
                            <span class="metric-value badge bg-success">${optimization.size_reduction}</span>
                        </div>` : ''}
                    ${optimization.quality_level ? 
                        `<div class="optimization-metric">
                            <span class="metric-label">质量等级:</span>
                            <span class="metric-value">${optimization.quality_level}</span>
                        </div>` : ''}
                </div>
            </div>
            <div class="applied-optimizations">
                <small class="text-muted">
                    <i class="fas fa-check-circle me-1"></i>
                    应用的优化: ${optimization.applied_optimizations.join(', ')}
                </small>
            </div>
        `;
        
        // 插入到分析结果区域
        const resultsDiv = document.getElementById('analysisResults');
        const qualityDiv = resultsDiv.querySelector('.quality-assessment');
        if (qualityDiv) {
            resultsDiv.insertBefore(optimizationDiv, qualityDiv.nextSibling);
        } else {
            resultsDiv.insertBefore(optimizationDiv, resultsDiv.firstChild);
        }
    }

    displayEnhancedPreviews(previews) {
        const previewContainer = document.getElementById('patternPreview');
        if (!previewContainer) return;
        
        // 创建预览标签页
        const tabsHtml = `
            <ul class="nav nav-tabs" id="previewTabs" role="tablist">
                <li class="nav-item" role="presentation">
                    <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#gridView">网格视图</button>
                </li>
                <li class="nav-item" role="presentation">
                    <button class="nav-link" data-bs-toggle="tab" data-bs-target="#stitchView">针目视图</button>
                </li>
                <li class="nav-item" role="presentation">
                    <button class="nav-link" data-bs-toggle="tab" data-bs-target="#chartView">编织图表</button>
                </li>
                <li class="nav-item" role="presentation">
                    <button class="nav-link" data-bs-toggle="tab" data-bs-target="#statsView">统计图表</button>
                </li>
            </ul>
            <div class="tab-content" id="previewTabContent">
                <div class="tab-pane fade show active" id="gridView">
                    <img src="${previews.grid_preview}" class="img-fluid" alt="网格预览">
                </div>
                <div class="tab-pane fade" id="stitchView">
                    <img src="${previews.stitch_preview}" class="img-fluid" alt="针目预览">
                </div>
                <div class="tab-pane fade" id="chartView">
                    <img src="${previews.chart_preview}" class="img-fluid" alt="编织图表">
                </div>
                <div class="tab-pane fade" id="statsView">
                    <img src="${previews.statistics_chart}" class="img-fluid" alt="统计图表">
                </div>
            </div>
        `;
        
        previewContainer.innerHTML = tabsHtml;
    }

    displayComplexityAnalysis(complexity) {
        const complexityDiv = document.createElement('div');
        complexityDiv.className = 'complexity-analysis mb-3';
        complexityDiv.innerHTML = `
            <h6><i class="fas fa-chart-line me-2"></i>图案复杂度分析</h6>
            <div class="row">
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-title">颜色变化频率</div>
                        <div class="metric-progress">
                            <div class="progress">
                                <div class="progress-bar" style="width: ${complexity.color_change_frequency * 100}%"></div>
                            </div>
                            <small>${(complexity.color_change_frequency * 100).toFixed(1)}%</small>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-title">细节密度</div>
                        <div class="metric-progress">
                            <div class="progress">
                                <div class="progress-bar bg-info" style="width: ${complexity.detail_density * 100}%"></div>
                            </div>
                            <small>${(complexity.detail_density * 100).toFixed(1)}%</small>
                        </div>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="metric-card">
                        <div class="metric-title">整体复杂度</div>
                        <div class="metric-progress">
                            <div class="progress">
                                <div class="progress-bar bg-warning" style="width: ${complexity.overall_complexity * 100}%"></div>
                            </div>
                            <small>${(complexity.overall_complexity * 100).toFixed(1)}%</small>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        document.getElementById('analysisResults').appendChild(complexityDiv);
    }

    displayDifficultyRating(difficulty) {
        const difficultyDiv = document.createElement('div');
        difficultyDiv.className = 'difficulty-rating mb-3';
        difficultyDiv.innerHTML = `
            <h6><i class="fas fa-tasks me-2"></i>编织难度评估</h6>
            <div class="row">
                <div class="col-md-6">
                    <div class="difficulty-info">
                        <div class="difficulty-level badge bg-secondary fs-6 mb-2">${difficulty.difficulty_level}</div>
                        <div class="difficulty-score">
                            <span>难度评分: </span>
                            <div class="progress d-inline-block" style="width: 200px;">
                                <div class="progress-bar bg-danger" style="width: ${difficulty.difficulty_score * 100}%"></div>
                            </div>
                            <span class="ms-2">${(difficulty.difficulty_score * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="time-estimate">
                        <div><i class="fas fa-clock me-1"></i>预估时间: ${difficulty.time_investment.estimated_hours} 小时</div>
                        <div><i class="fas fa-calendar me-1"></i>建议编织时间: ${difficulty.time_investment.estimated_sessions} 次</div>
                        <div><small class="text-muted">每天约 ${difficulty.time_investment.daily_progress_stitches} 针</small></div>
                    </div>
                </div>
            </div>
            <div class="skill-requirements mt-2">
                <small><strong>技能要求:</strong> ${difficulty.skill_requirements.join(', ')}</small>
            </div>
        `;
        
        document.getElementById('analysisResults').appendChild(difficultyDiv);
    }

    displayColorPalette(palette) {
        const colorPaletteDiv = document.getElementById('colorPalette');
        colorPaletteDiv.innerHTML = '';

        palette.forEach((color, index) => {
            const swatch = document.createElement('div');
            swatch.className = 'color-swatch';
            swatch.style.backgroundColor = color.hex;
            swatch.title = `${color.hex} (${(color.proportion * 100).toFixed(1)}%)`;
            
            const info = document.createElement('div');
            info.className = 'color-info';
            info.textContent = `${(color.proportion * 100).toFixed(1)}%`;
            swatch.appendChild(info);
            
            colorPaletteDiv.appendChild(swatch);
        });
    }

    displayStatistics(statistics) {
        const statsDiv = document.getElementById('statisticsInfo');
        statsDiv.innerHTML = `
            <div class="stats-item">
                <span class="stats-label">总针数:</span>
                <span class="stats-value">${statistics.total_stitches}</span>
            </div>
            <div class="stats-item">
                <span class="stats-label">总行数:</span>
                <span class="stats-value">${statistics.total_rows}</span>
            </div>
            <div class="stats-item">
                <span class="stats-label">每行针数:</span>
                <span class="stats-value">${statistics.stitches_per_row}</span>
            </div>
            <div class="stats-item">
                <span class="stats-label">复杂度:</span>
                <span class="stats-value">${(statistics.complexity_score * 100).toFixed(1)}%</span>
            </div>
            <div class="stats-item">
                <span class="stats-label">预估时间:</span>
                <span class="stats-value">${statistics.estimated_time_minutes} 分钟</span>
            </div>
        `;
    }

    displayKnittingInstructions(instructions) {
        const instructionsDiv = document.getElementById('instructionsList');
        instructionsDiv.innerHTML = instructions.map((instruction, index) => 
            `<div class="instruction-row">${instruction}</div>`
        ).join('');
    }

    displayPatternPreview(previewUrl) {
        const preview = document.getElementById('patternPreview');
        preview.innerHTML = `<img src="${previewUrl}" alt="编织模式预览" class="img-fluid">`;
    }

    async convertPattern() {
        if (!this.currentFileId || !this.patternResult) {
            this.showToast('错误', '请先分析图像', 'error');
            return;
        }

        this.showProgress(60, '正在转换模式...');

        const format = document.getElementById('exportFormat').value;
        const patternName = document.getElementById('patternName').value;

        const parameters = {
            max_colors: parseInt(document.getElementById('maxColors').value),
            target_width: parseInt(document.getElementById('patternWidth').value),
            target_height: parseInt(document.getElementById('patternHeight').value),
            stitch_type: document.getElementById('stitchType').value,
            pattern_name: patternName,
            export_date: new Date().toISOString().split('T')[0]
        };

        try {
            const response = await fetch('/convert', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    file_id: this.currentFileId,
                    format: format,
                    parameters: parameters
                })
            });

            const result = await response.json();

            if (result.success) {
                this.showProgress(100, '转换完成！');
                
                // 触发下载
                window.location.href = result.download_url;
                
                this.showToast('成功', `文件转换成功！正在下载 ${format.toUpperCase()} 格式文件`, 'success');
            } else {
                throw new Error(result.error || '转换失败');
            }
        } catch (error) {
            console.error('Conversion error:', error);
            this.showToast('错误', `转换失败: ${error.message}`, 'error');
        } finally {
            setTimeout(() => this.hideProgress(), 2000);
        }
    }

    showProgress(percentage, text) {
        const progressCard = document.getElementById('progressCard');
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');

        progressCard.style.display = 'block';
        progressBar.style.width = `${percentage}%`;
        progressText.textContent = text;

        // 禁用按钮
        document.getElementById('analyzeBtn').disabled = true;
        document.getElementById('convertBtn').disabled = true;
    }

    hideProgress() {
        setTimeout(() => {
            document.getElementById('progressCard').style.display = 'none';
            
            // 启用按钮
            document.getElementById('analyzeBtn').disabled = false;
            document.getElementById('convertBtn').disabled = false;
        }, 1000);
    }

    showToast(title, message, type = 'info') {
        const toast = document.getElementById('toast');
        const toastBody = document.getElementById('toastBody');
        
        // 设置图标
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'error' ? 'exclamation-triangle' : 'info-circle';
        
        // 设置颜色
        const colorClass = type === 'success' ? 'text-success' : 
                          type === 'error' ? 'text-danger' : 'text-info';
        
        document.querySelector('#toast .toast-header i').className = `fas fa-${icon} me-2 ${colorClass}`;
        document.querySelector('#toast .toast-header strong').textContent = title;
        toastBody.textContent = message;
        
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
    }
    
    displaySockDetectionResult(sockDetection) {
        // 移除之前的袜子检测结果
        const existingAlert = document.querySelector('.sock-detection-alert');
        if (existingAlert) {
            existingAlert.remove();
        }
        
        // 创建袜子检测结果提示
        const alertDiv = document.createElement('div');
        alertDiv.className = 'sock-detection-alert alert mb-3';
        
        let alertClass, icon, message;
        
        if (sockDetection.is_sock) {
            alertClass = 'alert-success';
            icon = 'fas fa-check-circle';
            message = `🧦 检测到袜子图像 (置信度: ${(sockDetection.confidence * 100).toFixed(1)}%)`;
        } else {
            alertClass = 'alert-info';
            icon = 'fas fa-info-circle';
            message = '📸 检测为非袜子图像';
        }
        
        alertDiv.className += ` ${alertClass}`;
        alertDiv.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="${icon} me-2"></i>
                <div>
                    <strong>${message}</strong>
                    <br>
                    <small class="text-muted">
                        检测方法: ${sockDetection.detection_method} | 
                        处理模式: ${sockDetection.processing_mode}
                    </small>
                </div>
            </div>
        `;
        
        // 插入到分析结果的顶部
        const analysisResults = document.getElementById('analysisResults');
        analysisResults.insertBefore(alertDiv, analysisResults.firstChild);
    }
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new SockDesignConverter();
});

// 全局错误处理
window.addEventListener('error', (e) => {
    console.error('Global error:', e.error);
});

// 网络状态检测
window.addEventListener('online', () => {
    console.log('网络连接已恢复');
});

window.addEventListener('offline', () => {
    console.log('网络连接已断开');
});
