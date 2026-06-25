import os
import json
import shutil

def convert_coco_to_ulite_yolo(coco_json_path, output_labels_dir):
    """将 COCO JSON 转换为 U-Lite 需要的 YOLO 归一化多边形格式"""
    if not os.path.exists(coco_json_path):
        print(f"找不到标注文件: {coco_json_path}")
        return

    with open(coco_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 建立 image_id 到 image 信息的映射，用于获取宽和高进行归一化
    images_map = {img['id']: img for img in data['images']}

    if not os.path.exists(output_labels_dir):
        os.makedirs(output_labels_dir)

    # 按照 image_id 聚合标注
    annotations_by_image = {}
    for ann in data['annotations']:
        img_id = ann['image_id']
        if img_id not in annotations_by_image:
            annotations_by_image[img_id] = []
        annotations_by_image[img_id].append(ann)

    # 遍历每张图片，生成对应的 txt 文件
    for img_id, img_info in images_map.items():
        file_name = img_info['file_name']
        txt_name = os.path.splitext(file_name)[0] + '.txt'
        txt_path = os.path.join(output_labels_dir, txt_name)
        
        width = img_info['width']
        height = img_info['height']

        anns = annotations_by_image.get(img_id, [])
        
        with open(txt_path, 'w', encoding='utf-8') as f:
            for ann in anns:
                # U-Lite 需要所有目标都映射到 0 类别 (膀胱)
                class_id = 0 
                
                if 'segmentation' in ann and ann['segmentation']:
                    for seg in ann['segmentation']:
                        # seg 是一维列表 [x1, y1, x2, y2...]
                        # 将绝对坐标转换为 0~1 的归一化坐标
                        normalized_seg = []
                        for i in range(0, len(seg), 2):
                            x = seg[i] / width
                            y = seg[i+1] / height
                            normalized_seg.extend([x, y])
                        
                        # 格式: class_id x1 y1 x2 y2 ...
                        line = f"{class_id} " + " ".join([f"{val:.6f}" for val in normalized_seg]) + "\n"
                        f.write(line)

def prepare_ulite_dataset(src_dataset_dir, dst_dataset_dir):
    """重组目录结构，将 dataset3 整理成 U-Lite 要求的格式"""
    if not os.path.exists(dst_dataset_dir):
        os.makedirs(dst_dataset_dir)

    dst_images_dir = os.path.join(dst_dataset_dir, 'images')
    dst_labels_dir = os.path.join(dst_dataset_dir, 'labels')
    
    if not os.path.exists(dst_images_dir): os.makedirs(dst_images_dir)
    if not os.path.exists(dst_labels_dir): os.makedirs(dst_labels_dir)

    splits = ['train', 'valid', 'test']
    
    for split in splits:
        src_split_dir = os.path.join(src_dataset_dir, split)
        if not os.path.exists(src_split_dir):
            continue
            
        print(f"Processing {split} split...")
        
        # 1. 转换标签
        coco_json = os.path.join(src_split_dir, '_annotations.coco.json')
        convert_coco_to_ulite_yolo(coco_json, dst_labels_dir)
        
        # 2. 复制图片并记录列表
        img_files = [f for f in os.listdir(src_split_dir) if f.lower().endswith('.jpg')]
        
        txt_list_path = os.path.join(dst_dataset_dir, f"{split}.txt")
        with open(txt_list_path, 'w', encoding='utf-8') as f:
            for img_name in img_files:
                # 复制图片
                src_img = os.path.join(src_split_dir, img_name)
                dst_img = os.path.join(dst_images_dir, img_name)
                shutil.copy2(src_img, dst_img)
                
                # 写入文件名(不带后缀)到 train.txt / valid.txt
                base_name = os.path.splitext(img_name)[0]
                f.write(f"{base_name}\n")

    # 3. 创建 classes.txt
    with open(os.path.join(dst_dataset_dir, 'classes.txt'), 'w', encoding='utf-8') as f:
        f.write("Bladder\n")

    print(f"\n✅ 数据集已准备就绪，存放于: {dst_dataset_dir}")
    print("你可以通过以下命令启动训练：")
    print(f"python train.py --data data/dataset3_ulite --img-size 256 256 --cfg data/dataset3_ulite/param.yaml --workers 4 --epochs 300 --batch-size 16 --gpu 0 --amp --cache --save-dir runs/dataset3_ulite")

if __name__ == "__main__":
    src_dir = r"d:\algorithm\calculation\dataset3"
    dst_dir = r"d:\algorithm\u-lite\data\dataset3_ulite"
    prepare_ulite_dataset(src_dir, dst_dir)
    
    # 顺便把参数配置文件复制过去
    import shutil
    param_src = r"d:\algorithm\u-lite\data\chula\param.yaml"
    param_dst = r"d:\algorithm\u-lite\data\dataset3_ulite\param.yaml"
    if os.path.exists(param_src):
        shutil.copy2(param_src, param_dst)
        print(f"已复制配置文件至: {param_dst}")
