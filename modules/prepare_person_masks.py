from pathlib import Path
from modules.body_segmentor import BodySegmentor
from tqdm import tqdm

def prepare_masks():
    print("--- Starting Bulk Person Mask Preparation ---")
    
    segmentor = BodySegmentor()
    
    BASE = Path(__file__).parent
    PERSON_DIR = BASE / "data" / "person"
    MASK_DIR = BASE / "data" / "person_masks"
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    
    images = list(PERSON_DIR.glob("*.jpg"))
    print(f"Found {len(images)} images to process.")
    
    for img_path in tqdm(images):
        try:
            res = segmentor.segment(img_path)
            segmentor.save_masks(res, img_path.stem, MASK_DIR)
        except Exception as e:
            print(f"Failed to process {img_path.name}: {e}")
            
    print(f"Finished. Masks saved in {MASK_DIR}")

if __name__ == "__main__":
    prepare_masks()
