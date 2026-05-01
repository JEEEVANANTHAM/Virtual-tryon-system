import os
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from rembg import remove
import tqdm

def preprocess_cloth(source_dir, cloth_dir, mask_dir, size=(512, 512)):
    """
    Standardizes cloth images to 512x512 and generates binary masks.
    """
    source_path = Path(source_dir)
    cloth_path = Path(cloth_dir)
    mask_path = Path(mask_dir)

    cloth_path.mkdir(parents=True, exist_ok=True)
    mask_path.mkdir(parents=True, exist_ok=True)

    extensions = ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']
    image_files = []
    for ext in extensions:
        image_files.extend(list(source_path.glob(ext)))
    
    image_files = sorted(image_files)
    print(f"Found {len(image_files)} images to process.")

    for i, img_path in enumerate(tqdm.tqdm(image_files)):
        try:
            # 1. Load Image
            img = Image.open(img_path).convert("RGB")
            
            # 2. Resize with Lanczos interpolation
            img_resized = img.resize(size, Image.Resampling.LANCZOS)
            
            # 3. Save standardized cloth image
            new_name = f"cloth_{i+1:03d}.jpg"
            save_path = cloth_path / new_name
            img_resized.save(save_path, "JPEG", quality=95)

            # 4. Generate Mask using rembg
            # rembg needs RGBA to get the alpha channel
            input_img = Image.open(save_path)
            output_rgba = remove(input_img)
            
            # Extract alpha channel
            alpha = np.array(output_rgba)[:, :, 3]
            
            # Create binary mask (White for cloth, Black for background)
            # Thresholding: alpha > 128 -> 255
            mask = np.where(alpha > 128, 255, 0).astype(np.uint8)
            
            # Save mask
            mask_name = f"cloth_{i+1:03d}.jpg" # Usually masks are PNG or same name JPG
            mask_save_path = mask_path / mask_name
            Image.fromarray(mask).save(mask_save_path)

        except Exception as e:
            print(f"Error processing {img_path.name}: {e}")

if __name__ == "__main__":
    # Settings
    BASE_DIR = Path(__file__).parent.parent
    SRC = BASE_DIR / "data" / "raw_cloth" # User puts raw images here
    CLOTH_OUT = BASE_DIR / "data" / "cloth"
    MASK_OUT = BASE_DIR / "data" / "cloth_mask"

    # Ensure source exists for the example
    SRC.mkdir(parents=True, exist_ok=True)
    
    print("Starting Cloth Preprocessing...")
    preprocess_cloth(SRC, CLOTH_OUT, MASK_OUT)
    print("Preprocessing Complete!")
