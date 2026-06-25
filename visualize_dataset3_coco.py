import os
import json
from PIL import Image, ImageDraw
import glob

def main():
    dataset_dir = r"d:\algorithm\calculation\dataset3"
    valid_dir = os.path.join(dataset_dir, "valid")
    output_dir = os.path.join(dataset_dir, "vis_results_coco")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    coco_path = os.path.join(valid_dir, "_annotations.coco.json")
    if not os.path.exists(coco_path):
        print(f"Error: {coco_path} not found.")
        return
        
    with open(coco_path, 'r') as f:
        coco_data = json.load(f)
        
    categories = {cat['id']: cat['name'] for cat in coco_data['categories']}
    images = {img['id']: img for img in coco_data['images']}
    
    img_to_anns = {}
    for ann in coco_data['annotations']:
        img_id = ann['image_id']
        if img_id not in img_to_anns:
            img_to_anns[img_id] = []
        img_to_anns[img_id].append(ann)
        
    html_content = """
    <html>
    <head>
        <title>Dataset COCO Segmentation Visualization</title>
        <style>
            body { font-family: sans-serif; background: #f0f2f5; margin: 20px; }
            .gallery { display: flex; flex-wrap: wrap; gap: 15px; justify-content: center; }
            .card { background: white; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); overflow: hidden; width: 320px; }
            .card img { width: 100%; height: auto; display: block; }
            .card-info { padding: 10px; font-size: 13px; color: #555; text-align: center; word-break: break-all; }
            h1 { text-align: center; color: #333; }
        </style>
    </head>
    <body>
        <h1>Dataset COCO Segmentation Visualization (dataset3/valid)</h1>
        <div class="gallery">
    """
    
    for img_id, img_info in images.items():
        file_name = img_info['file_name']
        img_path = os.path.join(valid_dir, file_name)
        
        if not os.path.exists(img_path):
            continue
            
        try:
            img = Image.open(img_path).convert("RGBA")
            overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
            draw_overlay = ImageDraw.Draw(overlay)
            draw_img = ImageDraw.Draw(img)
            
            anns = img_to_anns.get(img_id, [])
            for ann in anns:
                # 1. Draw Segmentation (Polygon)
                if 'segmentation' in ann and ann['segmentation']:
                    for seg in ann['segmentation']:
                        # seg is a flat list [x1, y1, x2, y2, ...]
                        poly = [(seg[i], seg[i+1]) for i in range(0, len(seg), 2)]
                        if len(poly) >= 2:
                            # Fill with semi-transparent cyan
                            draw_overlay.polygon(poly, fill=(0, 255, 255, 80))
                            # Draw outline
                            draw_img.line(poly + [poly[0]], fill=(0, 255, 255, 255), width=2)
                
                # 2. Draw BBox (Optional, kept as thin dashed line or just label)
                bbox = ann['bbox']
                x, y, w, h = bbox
                cat_id = ann['category_id']
                cat_name = categories.get(cat_id, str(cat_id))
                draw_img.text((x, y - 10), cat_name, fill="cyan")
            
            # Combine image and overlay
            combined = Image.alpha_composite(img, overlay).convert("RGB")
            
            save_path = os.path.join(output_dir, file_name)
            combined.save(save_path)
            
            html_content += f"""
                <div class="card">
                    <img src="{file_name}">
                    <div class="card-info">{file_name}</div>
                </div>
            """
        except Exception as e:
            print(f"Error processing {file_name}: {e}")
            
    html_content += """
        </div>
    </body>
    </html>
    """
    
    with open(os.path.join(output_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"Visualization complete. Results saved in: {output_dir}")

if __name__ == "__main__":
    main()
