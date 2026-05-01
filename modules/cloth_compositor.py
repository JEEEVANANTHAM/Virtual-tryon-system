import cv2
import numpy as np
from PIL import Image

class ClothCompositor:
    """
    Cloth Compositor Module.
    Blends warped cloth over person with occlusion handling (arms in front).
    """
    def __init__(self):
        pass

    def compose(self, person_img, warped_cloth, warp_mask, arms_mask, blend_softness=25):
        """
        Blends segments based on the occlusion principle with enhanced edge softness.
        """
        # Convert all to numpy float32
        p_img = np.array(person_img).astype(np.float32)
        c_img = np.array(warped_cloth).astype(np.float32)
        w_mask = np.array(warp_mask).astype(np.float32)
        a_mask = np.array(arms_mask).astype(np.float32)
        
        # 1. SHARPEN THE GARMENT (Erode Slightly before feathering)
        kernel = np.ones((5, 5), np.uint8)
        w_mask_eroded = cv2.erode(w_mask, kernel, iterations=1)
        
        # 2. Feather the warp mask edges
        feathered_mask = self._feather_mask(w_mask_eroded, blend_softness)
        # Reshape for broadcasting
        feathered_mask = feathered_mask[:, :, np.newaxis]
        
        # 3. Alpha blend cloth over person
        # This replaces person pixels with cloth pixels where feathered_mask > 0
        composite = c_img * feathered_mask + p_img * (1.0 - feathered_mask)
        
        # 4. Restore arms on top (Occlusion Handling)
        # Dilate arm mask slightly to ensure no shirt bleed-through at edges
        a_mask_dilated = cv2.dilate(a_mask, kernel, iterations=1) / 255.0
        a_mask_dilated = a_mask_dilated[:, :, np.newaxis]
        
        # Final mix: Keep person's original arms on top of the shirt-composite
        final_result = p_img * a_mask_dilated + composite * (1.0 - a_mask_dilated)
        
        # Clip and convert back to uint8
        final_result = np.clip(final_result, 0, 255).astype(np.uint8)
        return Image.fromarray(final_result)

    def _feather_mask(self, mask, radius):
        """
        Creates a smooth 0.0-1.0 transition gradient for blending.
        """
        if radius <= 0:
            return mask / 255.0
        
        # Blur the binary mask
        blurred = cv2.GaussianBlur(mask, (0, 0), sigmaX=radius)
        return blurred / 255.0

if __name__ == "__main__":
    print("ClothCompositor loaded.")
