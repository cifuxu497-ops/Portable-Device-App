import cv2
import numpy as np


def simulate_exposure(image, exposure=1.6, contrast=1.1, saturation=1.05):
    """
    模拟照片软件风格的亮度、曝光、对比度和饱和度增强。
    输入图像格式为 OpenCV BGR。
    """
    if image is None or image.size == 0:
        raise ValueError("输入图像为空")

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = cv2.split(hsv)

    v = np.clip(v * exposure, 0, 255)
    s = np.clip(s * saturation, 0, 255)

    hsv = cv2.merge((h, s, v))
    enhanced = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    gamma = 1.0 / contrast
    table = np.array([(i / 255.0) ** gamma * 255 for i in np.arange(256)]).astype("uint8")
    enhanced = cv2.LUT(enhanced, table)

    return enhanced


def calculate_nonzero_meangray(image):
    """
    计算图像中非零像素点的平均灰度值。
    """
    if image is None or image.size == 0:
        return 0.0

    if len(image.shape) == 3:
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray_image = image

    nonzero_pixels = gray_image[gray_image > 0]

    if nonzero_pixels.size == 0:
        return 0.0

    return float(np.mean(nonzero_pixels))


def otsu_thresholding(corrected):
    """
    使用 Otsu 方法进行自动阈值分割。
    """
    _, binary_mask = cv2.threshold(corrected, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary_mask


def detect_and_extract_bright_region(image, rect_width=220, rect_height=1200, enhance_brightness=True):
    """
    检测最大亮区，并以最大亮区中心为基准提取 220 × 1200 的试纸条区域。

    返回：
    result_image: 原图上绘制绿色大矩形框
    extracted_region: 提取出的完整试纸条区域
    processed_result_image: 曝光增强图上绘制绿色大矩形框
    """
    if image is None or image.size == 0:
        return None, None, None

    original_image = image.copy()

    if enhance_brightness:
        processed_image = simulate_exposure(
            image,
            exposure=1.6,
            contrast=1.1,
            saturation=1.05
        )
    else:
        processed_image = image.copy()

    gray = cv2.cvtColor(processed_image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return None, None, None

    max_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(max_contour)

    x_center = x + w // 2
    y_center = y + h // 2

    image_h, image_w = image.shape[:2]

    if image_w < rect_width or image_h < rect_height:
        raise ValueError(
            f"图像尺寸过小，当前尺寸为 {image_w}×{image_h}，需要至少 {rect_width}×{rect_height}"
        )

    x_new = max(0, x_center - rect_width // 2)
    y_new = max(0, y_center - rect_height // 2)

    x_new = min(x_new, image_w - rect_width)
    y_new = min(y_new, image_h - rect_height)

    extracted_region = original_image[y_new:y_new + rect_height, x_new:x_new + rect_width]

    result_image = original_image.copy()
    cv2.rectangle(
        result_image,
        (x_new, y_new),
        (x_new + rect_width, y_new + rect_height),
        (0, 255, 0),
        2
    )

    processed_result_image = processed_image.copy()
    cv2.rectangle(
        processed_result_image,
        (x_new, y_new),
        (x_new + rect_width, y_new + rect_height),
        (0, 255, 0),
        2
    )

    return result_image, extracted_region, processed_result_image


def background_correction_morphology_v2(image):
    """
    使用数学形态学背景校正方法提取深色条带。

    条带检测条件：
    宽度 90 到 220
    高度 20 到 100

    返回：
    blue_rect_gray_mean: 蓝色测量框区域的平均灰度
    corrected: 背景校正图
    binary_mask: 二值图
    found_band: 是否找到条带
    band_rects: 条带矩形框列表
    blue_rects: 蓝色测量框列表
    debug_image: 绘制检测框后的区域图
    """
    if image is None or image.size == 0:
        return 0.0, None, None, False, [], [], None

    debug_image = image.copy()

    red_channel = image[:, :, 2]

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (50, 150))
    background = cv2.morphologyEx(red_channel, cv2.MORPH_OPEN, kernel)

    corrected = cv2.subtract(red_channel, background)

    binary_mask = otsu_thresholding(corrected)

    noise_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, noise_kernel)

    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    found_band = False
    blue_rect_gray_mean = 0.0

    band_rects = []
    blue_rects = []

    center_x = image.shape[1] // 2
    center_y = image.shape[0] // 2

    min_width = 90
    max_width = 220
    min_height = 20
    max_height = 100

    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)

        if min_width <= w <= max_width and min_height <= h <= max_height:
            found_band = True
            band_rects.append((x, y, w, h))

            cv2.rectangle(debug_image, (x, y), (x + w, y + h), (0, 255, 0), 2)

            blue_x = x + w // 2 - 50
            blue_y = y + h // 2 - 15
            blue_w = 100
            blue_h = 30

            blue_x = max(0, min(blue_x, image.shape[1] - blue_w))
            blue_y = max(0, min(blue_y, image.shape[0] - blue_h))

            blue_region_original = gray_image[blue_y:blue_y + blue_h, blue_x:blue_x + blue_w]
            nonzero_pixels_original = blue_region_original[blue_region_original > 0]

            if nonzero_pixels_original.size > 0:
                blue_rect_gray_mean = float(np.mean(nonzero_pixels_original))
            else:
                blue_rect_gray_mean = 0.0

            blue_rects.append((blue_x, blue_y, blue_w, blue_h))
            cv2.rectangle(
                debug_image,
                (blue_x, blue_y),
                (blue_x + blue_w, blue_y + blue_h),
                (255, 0, 0),
                2
            )

            break

    if not found_band:
        blue_x = center_x - 50
        blue_y = center_y - 15
        blue_w = 100
        blue_h = 30

        blue_x = max(0, min(blue_x, image.shape[1] - blue_w))
        blue_y = max(0, min(blue_y, image.shape[0] - blue_h))

        blue_region_original = gray_image[blue_y:blue_y + blue_h, blue_x:blue_x + blue_w]
        nonzero_pixels_original = blue_region_original[blue_region_original > 0]

        if nonzero_pixels_original.size > 0:
            blue_rect_gray_mean = float(np.mean(nonzero_pixels_original))
        else:
            blue_rect_gray_mean = 0.0

        blue_rects.append((blue_x, blue_y, blue_w, blue_h))
        cv2.rectangle(
            debug_image,
            (blue_x, blue_y),
            (blue_x + blue_w, blue_y + blue_h),
            (255, 0, 0),
            2
        )

    return (
        blue_rect_gray_mean,
        corrected,
        binary_mask,
        found_band,
        band_rects,
        blue_rects,
        debug_image
    )


def analyze_strip_image(image):
    """
    后端主分析函数。

    处理流程：
    1. 曝光增强
    2. 最大亮区定位
    3. 提取 220 × 1200 区域
    4. T 区为 530 到 750
    5. C 区为 750 到 970
    6. 分别计算 Band_T、Band_C 和 T/C
    7. 返回前端需要的数值和图像
    """
    result_image, extracted_region, processed_result_image = detect_and_extract_bright_region(
        image,
        rect_width=220,
        rect_height=1200,
        enhance_brightness=True
    )

    if extracted_region is None:
        raise ValueError("未检测到发亮区域或区域过小")

    y_t_start, y_t_end = 530, 750
    y_c_start, y_c_end = 750, 970

    if extracted_region.shape[0] < y_c_end:
        raise ValueError(
            f"提取区域高度不足，当前高度为 {extracted_region.shape[0]}，需要至少 {y_c_end}"
        )

    rgb_area_t = extracted_region[y_t_start:y_t_end, :]
    rgb_area_c = extracted_region[y_c_start:y_c_end, :]

    (
        band_t,
        corrected_t,
        binary_mask_t,
        found_band_t,
        band_rects_t,
        blue_rects_t,
        debug_t
    ) = background_correction_morphology_v2(rgb_area_t)

    (
        band_c,
        corrected_c,
        binary_mask_c,
        found_band_c,
        band_rects_c,
        blue_rects_c,
        debug_c
    ) = background_correction_morphology_v2(rgb_area_c)

    tc_gray_ratio = float(band_t / band_c) if band_c > 0 else 0.0

    extracted_region_with_boxes = extracted_region.copy()

    cv2.rectangle(
        extracted_region_with_boxes,
        (0, y_t_start),
        (220, y_t_end),
        (255, 0, 0),
        2
    )

    cv2.rectangle(
        extracted_region_with_boxes,
        (0, y_c_start),
        (220, y_c_end),
        (0, 0, 255),
        2
    )

    for (x, y, w, h) in band_rects_t:
        y_shifted = y + y_t_start
        cv2.rectangle(
            extracted_region_with_boxes,
            (x, y_shifted),
            (x + w, y_shifted + h),
            (0, 255, 0),
            2
        )

    for (x, y, w, h) in band_rects_c:
        y_shifted = y + y_c_start
        cv2.rectangle(
            extracted_region_with_boxes,
            (x, y_shifted),
            (x + w, y_shifted + h),
            (0, 255, 0),
            2
        )

    for (x, y, w, h) in blue_rects_t:
        y_shifted = y + y_t_start
        cv2.rectangle(
            extracted_region_with_boxes,
            (x, y_shifted),
            (x + w, y_shifted + h),
            (255, 0, 0),
            2
        )

    for (x, y, w, h) in blue_rects_c:
        y_shifted = y + y_c_start
        cv2.rectangle(
            extracted_region_with_boxes,
            (x, y_shifted),
            (x + w, y_shifted + h),
            (255, 0, 0),
            2
        )

    return {
        "Band_T": float(band_t),
        "Band_C": float(band_c),
        "TC_gray_ratio": float(tc_gray_ratio),

        "found_band_T": bool(found_band_t),
        "found_band_C": bool(found_band_c),

        "processed_img": result_image,
        "processed_img_enhanced": processed_result_image,
        "extracted_region": extracted_region_with_boxes,

        "extracted_region_T": debug_t if debug_t is not None else rgb_area_t,
        "extracted_region_C": debug_c if debug_c is not None else rgb_area_c,

        "debug_T": debug_t,
        "debug_C": debug_c,
        "corrected_T": corrected_t,
        "corrected_C": corrected_c,
        "binary_mask_T": binary_mask_t,
        "binary_mask_C": binary_mask_c
    }