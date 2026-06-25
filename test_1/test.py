import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage.filters import gaussian
from skimage.segmentation import active_contour
import os
import glob

def extract_ultrasound_cone(img_gray):
    """
    按需求步骤提取超声锥体区域 (扇区)
    """
    # 步骤2：二值化处理 (去除近乎纯黑的背景)
    # 使用较低的阈值 (例如 15) 来区分有回声的锥体区域和无回声的黑色背景
    _, binary = cv2.threshold(img_gray, 15, 255, cv2.THRESH_BINARY)

    # 步骤3：形态学腐蚀（5x5结构元素）—— 去除边缘小噪点和细线
    kernel_5x5 = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    eroded = cv2.erode(binary, kernel_5x5, iterations=1)

    # 步骤4：形态学膨胀（5x5结构元素）—— 恢复形态，填补小空洞
    dilated = cv2.dilate(eroded, kernel_5x5, iterations=1)

    # 步骤5：轮廓检测（识别所有连通域边界）
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return img_gray, np.zeros_like(img_gray)

    # 步骤6：筛选最大面积轮廓（对应扫描扇区）
    max_contour = max(contours, key=cv2.contourArea)

    # 步骤7：填充该轮廓内部 (创建掩膜 mask)
    cone_mask = np.zeros_like(img_gray)
    cv2.drawContours(cone_mask, [max_contour], -1, 255, thickness=cv2.FILLED)

    # 步骤8：与原图按位与操作 —— 提取出干净的超声锥体区域
    clean_cone_img = cv2.bitwise_and(img_gray, img_gray, mask=cone_mask)

    return clean_cone_img, cone_mask

def extract_bladder_contour(clean_img, cone_mask):
    """
    在干净的锥体区域内，使用 Snake 算法提取膀胱轮廓
    """
    # 1. 预处理：降噪，超声图像斑点噪声多，需要强力平滑
    # 这里使用中值滤波去除椒盐/斑点噪声，再用高斯模糊平滑边缘
    smoothed = cv2.medianBlur(clean_img, 11)
    
    # 2. 寻找初始轮廓 (Initial Snake)
    # 膀胱内充满尿液，通常表现为无回声暗区 (黑色)。
    # 使用反向二值化寻找暗区，结合掩膜防止选到锥体外的黑色区域
    # 注意：这里的阈值 (45) 可能需要根据具体图像调整
    _, dark_regions = cv2.threshold(smoothed, 45, 255, cv2.THRESH_BINARY_INV)
    dark_regions = cv2.bitwise_and(dark_regions, dark_regions, mask=cone_mask)
    
    # 形态学开运算去除小块黑色噪点
    kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    opened_dark = cv2.morphologyEx(dark_regions, cv2.MORPH_OPEN, kernel_open, iterations=2)

    # 寻找最大暗区作为膀胱的初始估计
    contours, _ = cv2.findContours(opened_dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        print("未能在锥体内找到明显的暗区作为初始轮廓。")
        return None, None
        
    initial_contour = max(contours, key=cv2.contourArea)
    
    # 过滤掉过小的面积 (可能是误识别的血管或伪影)
    if cv2.contourArea(initial_contour) < 500:
        print("最大暗区面积过小，跳过。")
        return None, None

    # 将 OpenCV 轮廓格式转换为 skimage Snake 需要的 (N, 2) 数组格式，且顺序为 (行, 列) 或 (y, x)
    # OpenCV 轮廓形状为 (N, 1, 2) [x, y]
    init_pts = np.squeeze(initial_contour)
    # skimage 需要 [r, c] 也就是 [y, x]
    init_snake = np.fliplr(init_pts)

    # 3. 应用 Active Contour (Snake) 模型
    # active_contour 函数需要对图像进行一定程度的高斯模糊以计算梯度
    # 参数说明：
    # alpha: 长度惩罚，越大轮廓越平滑 (收缩力)
    # beta: 刚度惩罚，越大轮廓越不容易弯曲
    # gamma: 步长
    snake_result = active_contour(
        gaussian(clean_img, sigma=3, preserve_range=False),
        init_snake,
        alpha=0.015,
        beta=10,
        gamma=0.001,
        max_num_iter=2500
    )
    
    # 转换回 [x, y] 格式用于 OpenCV/Matplotlib 绘图
    final_snake_xy = np.fliplr(snake_result)
    
    return init_pts, final_snake_xy

def process_dataset(dataset_path):
    """
    处理文件夹下的图像并可视化
    """
    # 获取支持的图像格式
    image_extensions = ('*.jpg', '*.png', '*.bmp')
    image_files = []
    for ext in image_extensions:
        image_files.extend(glob.glob(os.path.join(dataset_path, ext)))
        
    if not image_files:
        print(f"在 {dataset_path} 中未找到图像文件。")
        return

    print(f"找到 {len(image_files)} 张图像，开始处理...")

    for img_path in image_files:
        print(f"Processing: {os.path.basename(img_path)}")
        
        # 读取灰度图
        original_img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        original_bgr = cv2.imread(img_path) # 用于彩色可视化
        
        if original_img is None:
            print(f"无法读取 {img_path}")
            continue

        # 阶段 1：提取锥体掩膜
        clean_cone_img, cone_mask = extract_ultrasound_cone(original_img)
        
        # 阶段 2：提取膀胱轮廓
        init_contour, final_snake = extract_bladder_contour(clean_cone_img, cone_mask)

        # 可视化
        plt.figure(figsize=(15, 5))
        
        # 图 1：原图 + 初始轮廓
        plt.subplot(1, 3, 1)
        plt.title("Original + Initial Contour")
        plt.imshow(cv2.cvtColor(original_bgr, cv2.COLOR_BGR2RGB))
        if init_contour is not None:
            # 绘制初始轮廓 (红色虚线)
            plt.plot(init_contour[:, 0], init_contour[:, 1], '--r', lw=2)
        plt.axis('off')

        # 图 2：提取出的锥体区域
        plt.subplot(1, 3, 2)
        plt.title("Extracted Ultrasound Cone")
        plt.imshow(clean_cone_img, cmap='gray')
        plt.axis('off')

        # 图 3：最终 Snake 轮廓
        plt.subplot(1, 3, 3)
        plt.title("Final Active Contour (Snake)")
        plt.imshow(cv2.cvtColor(original_bgr, cv2.COLOR_BGR2RGB))
        if final_snake is not None:
             # 绘制 Snake 结果 (绿色实线)
             plt.plot(final_snake[:, 0], final_snake[:, 1], '-g', lw=2)
        plt.axis('off')

        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    # 指定数据集路径
    dataset_dir = r"d:\algorithm\calculation\dataset3"
    process_dataset(dataset_dir)