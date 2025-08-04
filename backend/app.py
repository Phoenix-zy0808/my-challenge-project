# app.py - 您的主后端文件

from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import os
from pathlib import Path

# 从我们旁边的analyzer.py文件中，导入核心的分析器类
from analyzer import TestPaperAnalyzer, AnalysisError

# --- Flask 应用配置 ---
UPLOAD_FOLDER = 'uploads'  # 创建一个文件夹来存放用户上传的试卷
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 限制上传大小为16MB

# 确保上传文件夹存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# --- API 接口定义 ---

@app.route('/api/upload-and-analyze', methods=['POST'])
def upload_and_analyze_paper():
    """
    这是给前端调用的核心API接口。
    它接收上传的试卷文件，调用分析器处理，然后返回结果。
    """
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '请求中没有文件部分'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'success': False, 'message': '没有选择文件'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 将文件保存到服务器
        image_path = Path(app.config['UPLOAD_FOLDER']) / filename
        file.save(image_path)

        # --- 调用我们的分析器 ---
        try:
            output_directory = Path("output")  # 定义报告输出的文件夹
            analyzer = TestPaperAnalyzer(image_path=image_path, output_dir=output_directory)
            success = analyzer.run()  # 执行分析

            if success:
                # 分析成功后，找到生成的报告文件名
                report_filename = image_path.stem + "_深度诊断报告.html"
                # 这里可以返回报告的URL或其他成功信息
                return jsonify({
                    'success': True,
                    'message': '分析成功！',
                    'report_url': f'/output/{report_filename}'  # 假设output文件夹可以被前端访问
                })
            else:
                # 如果analyzer.run()内部处理了错误并返回False
                return jsonify({'success': False, 'message': 'AI分析过程中出现错误'}), 500

        except AnalysisError as e:
            # 捕获我们自定义的分析错误
            return jsonify({'success': False, 'message': str(e)}), 500
        except Exception as e:
            # 捕获其他未知错误
            return jsonify({'success': False, 'message': f'服务器发生未知错误: {str(e)}'}), 500

    return jsonify({'success': False, 'message': '文件类型不被允许'}), 400


# --- 原有的 "Hello World" 路由，可以保留用于测试 ---
@app.route('/')
def hello_world():
    return '后端服务器已成功运行！'


if __name__ == '__main__':
    app.run(debug=True, port=5000)  # 使用5000端口运行