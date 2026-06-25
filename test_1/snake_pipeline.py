import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage.segmentation import active_contour
from skimage.filters import gaussian

class BladderSnakeSegmenter:
    """
    超声膀胱轮廓提取器 (稳定基线版)
    采用: 形态学断头台 + 等距重采样 + 主动轮廓(Snake)
    """
    def __init__(self, snake_points=400):
        self.num_points = snake_points

    def extract_sector_mask(self, gray_image):
        """步骤 1：提取超声有效扇形掩膜"""
        _, binary = cv2.threshold(gray_image, 15, 255, cv2.THRESH_BINARY)
        
        kernel = np.ones((5, 5), np.uint8)
        eroded = cv2.erode(binary, kernel, iterations=1)
        dilated = cv2.dilate(eroded, kernel, iterations=1)
        
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            raise ValueError("未能检测到超声扇形区域")
            
        sector_contour = max(contours, key=cv2.contourArea)
        sector_mask = np.zeros_like(gray_image)
        cv2.drawContours(sector_mask, [sector_contour], -1, 255, thickness=cv2.FILLED)
        
        # 边缘收缩 15 像素，避开探头光晕和边缘标尺
        kernel_erode = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        safe_sector_mask = cv2.erode(sector_mask, kernel_erode, iterations=1)
        
        return safe_sector_mask, sector_contour

    def resample_contour(self, contour):
        """数学工具：等距插值重采样，保证 Snake 张力均匀"""
        pts = contour.reshape(-1, 2)
        pts = np.vstack((pts, pts[0])) # 闭合多边形
        
        dp = np.diff(pts, axis=0)
        dist = np.linalg.norm(dp, axis=1)
        cum_dist = np.concatenate(([0], np.cumsum(dist)))
        total_dist = cum_dist[-1]
        
        target_dist = np.linspace(0, total_dist, self.num_points)
        x_interp = np.interp(target_dist, cum_dist, pts[:, 0])
        y_interp = np.interp(target_dist, cum_dist, pts[:, 1])
        
        # 转换为 skimage 需要的 (y, x) 格式
        return np.column_stack((y_interp, x_interp))

    def process_image(self, img_path, output_path):
        """执行完整流水线并输出"""
        img = cv2.imread(img_path)
        if img is None:
            print(f"无法读取图像: {img_path}")
            return
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # ==========================================
        # 阶段一：扇形掩膜限制
        # ==========================================
        try:
            sector_mask, _ = self.extract_sector_mask(gray)
        except Exception as e:
            print(f"Skipping {img_path}: {e}")
            return
            
        clean_cone_gray = cv2.bitwise_and(gray, gray, mask=sector_mask)

        # ==========================================
        # 阶段二：形态学断头台 (核心清洗)
        # ==========================================
        blurred = cv2.medianBlur(clean_cone_gray, 11)
        _, dark_mask = cv2.threshold(blurred, 55, 255, cv2.THRESH_BINARY_INV)
        dark_mask = cv2.bitwise_and(dark_mask, dark_mask, mask=sector_mask)
        
        # 1. 闭运算：填补内部文本破洞
        kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_CLOSE, kernel_close, iterations=2)
        
        # 2. 开运算：大核斩断 V 型声影尾巴和侧边毛刺
        kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_OPEN, kernel_open, iterations=1)
        
        contours, _ = cv2.findContours(dark_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            print(f"Skipping {os.path.basename(img_path)}: 未找到膀胱核心。")
            return
            
        bladder_contour = max(contours, key=cv2.contourArea)
        init_snake = self.resample_contour(bladder_contour)

        # ==========================================
        # 阶段三：Snake 主动轮廓微调
        # ==========================================
        img_smooth = gaussian(clean_cone_gray, sigma=2.0, preserve_range=False)
        
        snake = active_contour(
            img_smooth,
            init_snake, 
            alpha=0.015,  # 低收缩力
            beta=0.5,     # 顺应褶皱
            gamma=0.01,   # 步长
            w_edge=3.0    # 边缘强力吸附
        )

        # ==========================================
        # 阶段四：可视化绘图
        # ==========================================
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        
        ax.plot(snake[:, 1], snake[:, 0], '-b', lw=3, label='Final Contour')
        
        ax.set_xticks([])
        ax.set_yticks([])
        ax.axis([0, img.shape[1], img.shape[0], 0])
        ax.legend(loc='upper right')
        plt.title(f"Active Contour (Snake) Baseline\n{os.path.basename(img_path)}", fontsize=12)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

# ================= 业务执行 =================
if __name__ == "__main__":
    img_path = r"d:\algorithm\calculation\dataset3\train\Apache_C62_Bladder_mp4-0113_jpg.rf.cf7ed84fdf2c172583674ff24c8b71ef.jpg"
    output_dir = r"d:\algorithm\calculation\snake_results"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    if not os.path.exists(img_path):
        print(f"找不到指定的图像: {img_path}")
    else:
        filename = os.path.basename(img_path)
        out_path = os.path.join(output_dir, f"snake_baseline_{filename}")
        
        segmenter = BladderSnakeSegmenter()
        print(f"正在使用基线版本处理图像: {filename}")
        segmenter.process_image(img_path, out_path)
        print(f"🎉 处理完成！结果已稳定保存至: {out_path}")