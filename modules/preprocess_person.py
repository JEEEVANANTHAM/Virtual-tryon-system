import os
from PIL import Image
from pathlib import Path
import tqdm

def preprocess_person(source_dir, person_dir, size=(768, 1024)):
    """
    Standardizes person images to 768x1024.
    """
    source_path = Path(source_dir)
    person_path = Path(person_dir)

    person_path.mkdir(parents=True, exist_ok=True)

    extensions = ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']
    image_files = []
    for ext in extensions:
        image_files.extend(list(source_path.glob(ext)))
    
    image_files = sorted(image_files)
    print(f"Found {len(image_files)} person images to process.")

    for i, img_path in enumerate(tqdm.tqdm(image_files)):
        try:
            # Load Image
            img = Image.open(img_path).convert("RGB")
            
            # Resize with Lanczos interpolation
            img_resized = img.resize(size, Image.Resampling.LANCZOS)
            
            # Save standardized person image
            new_name = f"person_{i+1:03d}.jpg"
            save_path = person_path / new_name
            img_resized.save(save_path, "JPEG", quality=95)

        except Exception as e:
            print(f"Error processing {img_path.name}: {e}")

if __name__ == "__main__":
    BASE_DIR = Path(__file__).parent.parent
    SRC = BASE_DIR / "data" / "raw_person"
    PERSON_OUT = BASE_DIR / "data" / "person"

    SRC.mkdir(parents=True, exist_ok=True)
    
    print("Starting Person Preprocessing...")
    preprocess_person(SRC, PERSON_OUT)
    print("Preprocessing Complete!")
