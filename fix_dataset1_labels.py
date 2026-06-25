import os, shutil

def fix():
    src = r"d:\algorithm\calculation\dataset1"
    dst = r"d:\algorithm\u-lite\data\dataset1_ulite"

    dst_img = os.path.join(dst, "images")
    dst_lbl = os.path.join(dst, "labels")
    os.makedirs(dst_img, exist_ok=True)
    os.makedirs(dst_lbl, exist_ok=True)

    for split in ["train", "valid", "test"]:
        src_img = os.path.join(src, split, "images")
        src_lbl = os.path.join(src, split, "labels")
        if not os.path.exists(src_img):
            continue

        imgs = [f for f in os.listdir(src_img) if f.endswith(".jpg")]

        with open(os.path.join(dst, f"{split}.txt"), "w") as lst:
            for fn in imgs:
                shutil.copy2(os.path.join(src_img, fn), dst_img)

                # Read original normalized label
                lbl_name = fn.replace(".jpg", ".txt")
                lbl_src = os.path.join(src_lbl, lbl_name)
                lbl_dst = os.path.join(dst_lbl, lbl_name)

                with open(lbl_src) as f:
                    lines = f.read().strip().splitlines()

                # Convert: normalized (0~1) -> pixel coords on 256x256
                # U-Lite treats stored values as pixel coords then scales by img_size / LOAD_SIZE
                # Since we'll use img_size=256 and LOAD_SIZE=256, storing pixel coords directly works
                with open(lbl_dst, "w") as f_out:
                    for line in lines:
                        parts = line.strip().split()
                        cls_id = parts[0]
                        coords = [float(x) for x in parts[1:]]
                        pixel_coords = []
                        for i in range(0, len(coords), 2):
                            x = int(coords[i] * 256)
                            y = int(coords[i+1] * 256)
                            pixel_coords.extend([str(x), str(y)])
                        f_out.write(f"{cls_id} " + " ".join(pixel_coords) + "\n")

                base = fn.replace(".jpg", "")
                lst.write(base + "\n")

        print(f"{split}: {len(imgs)} images (labels denormalized)")

    with open(os.path.join(dst, "classes.txt"), "w") as f:
        f.write("Bladder\n")
    shutil.copy2(r"d:\algorithm\u-lite\data\chula\param.yaml", os.path.join(dst, "param.yaml"))
    print("\nDone. Ready to train.")

if __name__ == "__main__":
    fix()
