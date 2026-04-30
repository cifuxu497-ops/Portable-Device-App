from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from flask_cors import CORS
import os
import cv2
import base64
import numpy as np
import threading
import json

from analysis_utils import analyze_strip_image


app = Flask(__name__)
CORS(app)


UPLOAD_FOLDER = 'temp_uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
STANDARD_CURVE_FILE = 'standard_curve.json'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """
    判断上传文件格式是否被允许。
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def cv2_to_base64(image):
    """
    将 OpenCV 图像编码为 PNG base64 字符串。
    """
    if image is None:
        return ''

    success, buffer = cv2.imencode('.png', image)

    if not success:
        return ''

    return base64.b64encode(buffer).decode('utf-8')


curve_lock = threading.Lock()


standard_curve_params = {
    "slope": None,
    "intercept": None,
    "r2": None,
    "raw_points": []
}


def load_standard_curve():
    """
    启动后端时加载标准曲线参数。
    """
    global standard_curve_params

    if not os.path.exists(STANDARD_CURVE_FILE):
        return

    try:
        with open(STANDARD_CURVE_FILE, 'r', encoding='utf-8') as f:
            saved_params = json.load(f)

        if isinstance(saved_params, dict):
            standard_curve_params.update(saved_params)

    except json.JSONDecodeError:
        print("standard_curve.json 内容不是合法 JSON，已使用默认标准曲线参数")
    except Exception as e:
        print(f"加载标准曲线参数失败: {e}")


def save_standard_curve():
    """
    保存标准曲线参数到文件。
    """
    with open(STANDARD_CURVE_FILE, 'w', encoding='utf-8') as f:
        json.dump(standard_curve_params, f, ensure_ascii=False, indent=2)


load_standard_curve()


def fit_linear_regression(x, y):
    """
    对标准曲线点进行线性拟合。
    """
    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)

    if len(x) < 2:
        raise ValueError("至少需要两个数据点进行拟合")

    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept

    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0

    return float(slope), float(intercept), float(r2)


def convert_tc_ratio_to_concentration(tc_ratio):
    """
    根据标准曲线将 T/C 转换为浓度。
    当前前端主要展示 T/C，该函数保留用于兼容标准曲线相关功能。
    """
    with curve_lock:
        slope = standard_curve_params.get('slope')
        intercept = standard_curve_params.get('intercept')

    if slope is None or intercept is None:
        return 0.0

    if slope == 0:
        return 0.0

    return float((tc_ratio - intercept) / slope)


@app.route('/', methods=['GET'])
def index():
    """
    后端健康检查接口。
    """
    return jsonify({
        'message': 'Strip analysis backend is running',
        'available_routes': [
            '/analyze_image',
            '/batch_analyze',
            '/fit_standard_curve',
            '/get_standard_curve',
            '/get_standard_curve_image'
        ]
    }), 200


@app.route('/fit_standard_curve', methods=['POST'])
def fit_standard_curve_api():
    """
    拟合标准曲线。
    请求格式：
    {
        "points": [
            {"x": 1, "y": 0.2},
            {"x": 2, "y": 0.4}
        ]
    }
    """
    data = request.json

    if not data or 'points' not in data:
        return jsonify({'error': '请提供 points 字段'}), 400

    points = data['points']

    try:
        x = [float(p['x']) for p in points]
        y = [float(p['y']) for p in points]

        slope, intercept, r2 = fit_linear_regression(x, y)

        with curve_lock:
            standard_curve_params['slope'] = slope
            standard_curve_params['intercept'] = intercept
            standard_curve_params['r2'] = r2
            standard_curve_params['raw_points'] = points
            save_standard_curve()

        return jsonify({
            'message': '标准曲线拟合成功',
            'slope': slope,
            'intercept': intercept,
            'r2': r2,
            'raw_points': points
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/get_standard_curve', methods=['GET'])
def get_standard_curve():
    """
    获取当前标准曲线参数。
    """
    with curve_lock:
        if standard_curve_params.get('slope') is None:
            return jsonify({'error': '尚未拟合标准曲线'}), 404

        return jsonify(standard_curve_params), 200


@app.route('/get_standard_curve_image', methods=['GET'])
def get_standard_curve_image():
    """
    标准曲线图像接口，目前暂不生成图片。
    """
    return jsonify({'error': '暂不支持生成标准曲线图像'}), 501


@app.route('/analyze_image', methods=['POST'])
def analyze_image():
    """
    单张试纸条图片分析接口。

    前端上传字段名：
    image

    返回：
    Band_T
    Band_C
    TC_gray_ratio
    found_band_T
    found_band_C
    processed_img_base64
    extracted_region_base64
    extracted_region_T_base64
    extracted_region_C_base64
    """
    print("收到 analyze_image 请求")

    if 'image' not in request.files:
        return jsonify({'error': '未检测到上传文件'}), 400

    file = request.files['image']

    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': '文件格式不被支持，仅支持 png、jpg、jpeg'}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    try:
        file.save(file_path)
        print(f"已保存上传图片至: {file_path}")

        image = cv2.imread(file_path)

        if image is None:
            return jsonify({'error': '无法读取上传的图片'}), 500

        result = analyze_strip_image(image)

        processed_img_b64 = cv2_to_base64(result.get('processed_img'))
        extracted_region_b64 = cv2_to_base64(result.get('extracted_region'))
        extracted_region_t_b64 = cv2_to_base64(result.get('extracted_region_T'))
        extracted_region_c_b64 = cv2_to_base64(result.get('extracted_region_C'))

        concentration = convert_tc_ratio_to_concentration(
            float(result.get('TC_gray_ratio', 0))
        )

        response_data = {
            'Band_T': round(float(result.get('Band_T', 0)), 4),
            'Band_C': round(float(result.get('Band_C', 0)), 4),
            'TC_gray_ratio': round(float(result.get('TC_gray_ratio', 0)), 4),

            'found_band_T': bool(result.get('found_band_T', False)),
            'found_band_C': bool(result.get('found_band_C', False)),

            'Concentration_ng_per_mL': round(float(concentration), 4),

            'processed_img_base64': processed_img_b64,
            'extracted_region_base64': extracted_region_b64,
            'extracted_region_T_base64': extracted_region_t_b64,
            'extracted_region_C_base64': extracted_region_c_b64
        }

        return jsonify(response_data), 200

    except Exception as e:
        print("分析失败:", str(e))
        return jsonify({'error': str(e)}), 500


@app.route('/batch_analyze', methods=['POST'])
def batch_analyze():
    """
    批量试纸条图片分析接口。

    前端上传字段名：
    images

    返回：
    results 数组。
    每张图返回 Band_T、Band_C、TC_gray_ratio 等信息。
    """
    print("收到 batch_analyze 批量请求")

    if 'images' not in request.files:
        return jsonify({'error': '未检测到上传的图片文件列表，请使用 images 字段上传多张图片'}), 400

    files = request.files.getlist('images')

    if len(files) == 0:
        return jsonify({'error': '上传的图片列表为空'}), 400

    results = []

    for file in files:
        if file.filename == '':
            results.append({
                'filename': '未知文件',
                'error': '文件名为空'
            })
            continue

        if not allowed_file(file.filename):
            results.append({
                'filename': file.filename,
                'error': '文件格式不被支持，仅支持 png、jpg、jpeg'
            })
            continue

        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)

        try:
            file.save(file_path)
            print(f"已保存上传图片至: {file_path}")

            image = cv2.imread(file_path)

            if image is None:
                results.append({
                    'filename': filename,
                    'error': '无法读取上传的图片'
                })
                continue

            result = analyze_strip_image(image)

            processed_img_b64 = cv2_to_base64(result.get('processed_img'))
            extracted_region_b64 = cv2_to_base64(result.get('extracted_region'))
            extracted_region_t_b64 = cv2_to_base64(result.get('extracted_region_T'))
            extracted_region_c_b64 = cv2_to_base64(result.get('extracted_region_C'))

            concentration = convert_tc_ratio_to_concentration(
                float(result.get('TC_gray_ratio', 0))
            )

            results.append({
                'filename': filename,

                'Band_T': round(float(result.get('Band_T', 0)), 4),
                'Band_C': round(float(result.get('Band_C', 0)), 4),
                'TC_gray_ratio': round(float(result.get('TC_gray_ratio', 0)), 4),

                'found_band_T': bool(result.get('found_band_T', False)),
                'found_band_C': bool(result.get('found_band_C', False)),

                'Concentration_ng_per_mL': round(float(concentration), 4),

                'processed_img_base64': processed_img_b64,
                'extracted_region_base64': extracted_region_b64,
                'extracted_region_T_base64': extracted_region_t_b64,
                'extracted_region_C_base64': extracted_region_c_b64
            })

        except Exception as e:
            print(f"{filename} 分析失败: {str(e)}")
            results.append({
                'filename': filename,
                'error': str(e)
            })

    return jsonify({'results': results}), 200


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )