import os
import shutil

def main():
    src = r"d:\algorithm\calculation\dataset1"
    dst = r"d:\algorithm\u-lite\data\dataset1_ulite"
    
    dst_img = os.path.join(dst, "images")
    dst_lbl = os.path.join(dst, "labels")
    os.makedirs(dst_img, exist_ok=True)
    os.makedirs(dst_lbl, exist_ok=True)

    splits = ["train", "valid", "test"]

    for split in splits:
        src_img_dir = os.path.join(src, split, "images")
        src_lbl_dir = os.path.join(src, split, "labels")
        
        if not os.path.exists(src_img_dir):
            continue
            
        imgs = [f for f in os.listdir(src_img_dir) if f.endswith(".jpg")]
        
        with open(os.path.join(dst, f"{split}.txt"), "w") as lst:
            for fname in imgs:
                # copy images and labels
                shutil.copy2(os.path.join(src_img_dir, fname), dst_img)
                lbl_name = fname.replace(".jpg", ".txt")
                shutil.copy2(os.path.join(src_lbl_dir, lbl_name), dst_lbl)
                
                base = fname.replace(".jpg", "")
                lst.write(base + "\n")
        
        print(f"{split}: {len(imgs)} images")

    # classes.txt
    with open(os.path.join(dst, "classes.txt"), "w") as f:
        f.write("Bladder\n")
    
    # param.yaml (copy from chula)
    shutil.copy2(r"d:\algorithm\u-lite\data\chula\param.yaml", os.path.join(dst, "param.yaml"))
    
    print(f"\nDone. Output: {dst}")
    print("Ready to finetune with:")
    print(f"python train.py --data data/dataset1_ulite --img-size 256 256 --weights runs/chula/best.pth.tar --cfg data/dataset1_ulite/param.yaml --workers 0 --epochs 100 --batch-size 4 --gpu 0 --save-dir runs/dataset1_finetune")

if __name__ == "__main__":
    main()
