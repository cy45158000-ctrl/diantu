// 浏览器控制台调试脚本
// 在浏览器开发者工具的控制台中运行此脚本

console.log("🔧 开始前端调试测试...");

// 1. 检查应用实例
if (typeof app !== 'undefined') {
    console.log("✅ SockDesignConverter应用实例存在");
    console.log("当前文件ID:", app.currentFileId);
} else {
    console.log("❌ 应用实例不存在");
}

// 2. 检查DOM元素
const elementsToCheck = [
    'uploadArea',
    'fileInput', 
    'analysisButton',
    'optimizeSize',
    'removeMetadata',
    'simplifyColors',
    'removeTransparency'
];

console.log("🔍 检查关键DOM元素:");
elementsToCheck.forEach(id => {
    const element = document.getElementById(id);
    if (element) {
        console.log(`✅ ${id}: 存在`);
    } else {
        console.log(`❌ ${id}: 不存在`);
    }
});

// 3. 测试网络连接
console.log("🌐 测试服务器连接:");
fetch('/upload', {
    method: 'OPTIONS'
}).then(response => {
    console.log(`✅ 服务器连接正常 (状态: ${response.status})`);
}).catch(error => {
    console.log(`❌ 服务器连接失败: ${error.message}`);
});

// 4. 创建测试图像上传
function createTestBlob() {
    // 创建一个小的测试图像
    const canvas = document.createElement('canvas');
    canvas.width = 50;
    canvas.height = 50;
    const ctx = canvas.getContext('2d');
    
    // 绘制简单图案
    ctx.fillStyle = 'blue';
    ctx.fillRect(0, 0, 50, 50);
    ctx.fillStyle = 'red';
    ctx.fillRect(10, 10, 30, 30);
    
    return new Promise(resolve => {
        canvas.toBlob(resolve, 'image/png');
    });
}

// 5. 完整的上传和分析测试
async function runCompleteTest() {
    try {
        console.log("🧪 开始完整测试流程...");
        
        // 创建测试图像
        const testBlob = await createTestBlob();
        console.log("✅ 测试图像创建成功");
        
        // 模拟文件上传
        const formData = new FormData();
        formData.append('file', testBlob, 'test.png');
        
        const uploadResponse = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!uploadResponse.ok) {
            throw new Error(`上传失败: ${uploadResponse.status}`);
        }
        
        const uploadResult = await uploadResponse.json();
        console.log("✅ 文件上传成功:", uploadResult.file_id);
        
        // 测试分析
        const analyzeResponse = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                file_id: uploadResult.file_id,
                parameters: {
                    max_colors: 8,
                    target_width: 40,
                    target_height: 40,
                    quality_mode: 'high',
                    optimization_preset: 'web_optimized'
                }
            })
        });
        
        if (!analyzeResponse.ok) {
            throw new Error(`分析失败: ${analyzeResponse.status}`);
        }
        
        const analyzeResult = await analyzeResponse.json();
        console.log("✅ 图像分析成功");
        console.log("分析结果:", analyzeResult);
        
        // 检查关键结果字段
        if (analyzeResult.success) {
            console.log("🎉 完整测试流程成功!");
            
            if (analyzeResult.sock_detection) {
                console.log("🧦 袜子检测结果:", analyzeResult.sock_detection);
            }
            
            if (analyzeResult.analysis && analyzeResult.analysis.optimization_info) {
                console.log("📊 优化信息:", analyzeResult.analysis.optimization_info);
            }
        } else {
            console.log("❌ 分析返回失败状态");
        }
        
    } catch (error) {
        console.error("❌ 测试失败:", error);
        console.error("错误详情:", error.stack);
    }
}

// 显示使用说明
console.log(`
🎯 使用说明:
1. 运行 runCompleteTest() 来执行完整的测试流程
2. 检查上面的DOM元素检查结果
3. 查看网络连接状态
4. 如果有错误，检查控制台的详细错误信息

💡 现在可以运行: runCompleteTest()
`);

console.log("🔧 调试脚本加载完成!");
