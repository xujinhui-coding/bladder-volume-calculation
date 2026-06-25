import os
import cv2
import numpy as np

class BladderCalculator:
    def __init__(self, pixel_to_cm_ratio=0.08):
        self.pixel_to_cm = pixel_to_cm_ratio

    def segment(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, mask_all = cv2.threshold(gray, 15, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(mask_all, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours: return np.zeros_like(gray)
        sector_contour = max(contours, key=cv2.contourArea)
        sector_mask = np.zeros_like(gray)
        cv2.drawContours(sector_mask, [sector_contour], -1, 255, thickness=cv2.FILLED)
        safe_sector = cv2.erode(sector_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)), iterations=1)
        blurred = cv2.medianBlur(gray, 11)
        _, dark_mask = cv2.threshold(blurred, 65, 255, cv2.THRESH_BINARY_INV)
        dark_mask = cv2.bitwise_and(dark_mask, safe_sector)
        dark_mask_closed = cv2.morphologyEx(dark_mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)), iterations=2)
        cores = cv2.morphologyEx(dark_mask_closed, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)), iterations=1)
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(cores, connectivity=8)
        best_label = -1
        max_score = -1
        w_center = gray.shape[1] // 2
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area < 500: continue
            cx, _ = centroids[i]
            score = area * (1.0 - ((abs(cx - w_center) / float(w_center)) ** 2))
            if score > max_score: max_score = score; best_label = i
        if best_label == -1: return np.zeros_like(gray)
        markers = np.zeros_like(gray, dtype=np.int32)
        markers[dark_mask_closed == 0] = 1 
        for i in range(1, num_labels):
            if i != best_label: markers[labels == i] = 1
        markers[labels == best_label] = 255
        cv2.watershed(cv2.cvtColor(blurred, cv2.COLOR_GRAY2BGR), markers)
        final_mask = np.zeros_like(gray, dtype=np.uint8)
        final_mask[markers == 255] = 255
        return cv2.morphologyEx(final_mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))

    def get_metrics(self, mask):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours: return 0, 0
        largest = max(contours, key=cv2.contourArea)
        if len(largest) >= 5:
            _, (d_min, d_maj), _ = cv2.fitEllipse(largest)
        else:
            _, (d_min, d_maj), _ = cv2.minAreaRect(largest)
        return d_maj * self.pixel_to_cm, d_min * self.pixel_to_cm

def main():
    img_dir = r"d:\algorithm\calculation\dataset3\vis_results_coco"
    # 获取前两个 jpg 图像
    files = sorted([f for f in os.listdir(img_dir) if f.endswith(".jpg")])
    if len(files) < 2:
        print("Not enough images.")
        return

    p1 = os.path.join(img_dir, files[0])
    p2 = os.path.join(img_dir, files[1])
    
    print(f"Processing orthogonal pair:\n1. {files[0]}\n2. {files[1]}")
    
    calc = BladderCalculator()
    
    img1 = cv2.imread(p1)
    img2 = cv2.imread(p2)
    
    # 图像 1 (横断面): 获取 W 和 D
    m1 = calc.segment(img1)
    W, D = calc.get_metrics(m1)
    
    # 图像 2 (纵切面): 获取 H
    m2 = calc.segment(img2)
    H, _ = calc.get_metrics(m2)
    
    # 计算容积
    volume = 0.52 * W * D * H
    
    print("-" * 30)
    print(f"Metrics:")
    print(f"  Width (W): {W:.2f} cm")
    print(f"  Depth (D): {D:.2f} cm")
    print(f"  Height (H): {H:.2f} cm")
    print(f"Final Volume: {volume:.2f} mL")
    print("-" * 30)

if __name__ == "__main__":
    main()
