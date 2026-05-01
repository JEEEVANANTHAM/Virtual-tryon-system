"""
organize_cloth_images.py
══════════════════════════════════════════════════════════════════
Renames and organizes your 60 cloth images into correct structure

HOW TO USE:
1. Put ALL your 60 cloth images into one folder
2. Update SOURCE_FOLDER path below to that folder
3. Run: python organize_cloth_images.py
══════════════════════════════════════════════════════════════════
"""

import shutil
from pathlib import Path

# ── UPDATE THESE PATHS ────────────────────────────────────────────

# Folder where your 60 images currently are
SOURCE_FOLDER = Path(r"C:\Users\sathy\OneDrive\Desktop\my_cloth_images")

# Destination — your new project folder
DEST_FOLDER = Path(r"C:\Users\sathy\OneDrive\Desktop\virtual_tryon_system\data\cloth")

# ─────────────────────────────────────────────────────────────────

GREEN = "\033[92m"; BLUE = "\033[94m"; BOLD = "\033[1m"; RESET = "\033[0m"

def organize():
    print(f"\n{BOLD}{BLUE}════════════════════════════════════════{RESET}")
    print(f"{BOLD}{BLUE}  Cloth Image Organizer{RESET}")
    print(f"{BOLD}{BLUE}════════════════════════════════════════{RESET}\n")

    # Create destination
    DEST_FOLDER.mkdir(parents=True, exist_ok=True)

    # Find all images
    exts   = ["*.jpg", "*.jpeg", "*.png", "*.JPG", "*.PNG", "*.JPEG"]
    images = []
    for ext in exts:
        images.extend(list(SOURCE_FOLDER.glob(ext)))
    images = sorted(images)

    print(f"  Found {len(images)} images in source folder\n")

    # Copy and rename
    for i, img in enumerate(images):
        new_name = f"cloth_{i+1:03d}.jpg"
        dest     = DEST_FOLDER / new_name

        # Convert to JPG if PNG
        if img.suffix.lower() == '.png':
            from PIL import Image
            im = Image.open(img).convert("RGB")
            im.save(str(dest), "JPEG", quality=92)
        else:
            shutil.copy2(str(img), str(dest))

        print(f"  {GREEN}✓{RESET}  {img.name:<35} → {new_name}")

    print(f"\n{GREEN}{BOLD}Done! {len(images)} images organized.{RESET}")
    print(f"\n  Saved to: {DEST_FOLDER}")
    print(f"\n  Your folder structure:")
    print(f"  virtual_tryon_system/")
    print(f"  └── data/")
    print(f"      └── cloth/")
    print(f"          ├── cloth_001.jpg")
    print(f"          ├── cloth_002.jpg")
    print(f"          └── ... ({len(images)} total) ✅\n")


if __name__ == "__main__":
    organize()
