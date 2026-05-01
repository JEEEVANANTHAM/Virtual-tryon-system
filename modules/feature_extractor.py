import cv2
import numpy as np
from sklearn.cluster import KMeans
from skimage.feature import local_binary_pattern

class FeatureExtractor:
    def __init__(self):
        pass

    def extract(self, tryon_image_path, upper_mask=None, body_info=None):
        img_bgr = cv2.imread(str(tryon_image_path))
        if img_bgr is None:
            raise ValueError(f"Could not read try-on image {tryon_image_path}")

        h, w = img_bgr.shape[:2]
        if upper_mask is None:
            upper_mask = np.ones((h, w), dtype=np.uint8) * 255
            
        color_dom, dom_colors_hex, v_val, s_val = self._extract_color(img_bgr, upper_mask)
        img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        contrast_lvl, std_val = self._extract_contrast(img_gray, upper_mask)
        texture_dns, entropy_val = self._extract_texture(img_gray, upper_mask)
        silhouette_per, aspect_ratio, solidity = self._extract_silhouette(upper_mask, body_info, w)

        return {
            "color_dominance": color_dom,
            "contrast_level": contrast_lvl,
            "texture_density": texture_dns,
            "silhouette_perception": silhouette_per,
            "raw_values": {
                "color_v": float(v_val),
                "color_s": float(s_val),
                "contrast_std": float(std_val),
                "lbp_entropy": float(entropy_val),
                "aspect_ratio": float(aspect_ratio),
                "solidity": float(solidity),
                "dominant_colors": dom_colors_hex
            }
        }

    def _extract_color(self, img_bgr, mask):
        img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
        masked_pixels = img_hsv[mask > 0]
        
        if len(masked_pixels) < 10:
            return "neutral", [], 0.0, 0.0

        # Subsample to speed up KMeans if too many pixels
        if len(masked_pixels) > 10000:
            indices = np.random.choice(len(masked_pixels), 10000, replace=False)
            masked_pixels = masked_pixels[indices]

        kmeans = KMeans(n_clusters=3, n_init=10, random_state=42)
        kmeans.fit(masked_pixels)
        
        counts = np.bincount(kmeans.labels_)
        dominant_idx = np.argmax(counts)
        dominant_center = kmeans.cluster_centers_[dominant_idx]
        
        H, S, V = dominant_center
        
        # Convert clusters to hex for UI
        hex_colors = []
        for center in kmeans.cluster_centers_:
            hsv_pixel = np.uint8([[[center[0], center[1], center[2]]]])
            bgr_pixel = cv2.cvtColor(hsv_pixel, cv2.COLOR_HSV2BGR)[0][0]
            hex_color = "#{:02x}{:02x}{:02x}".format(bgr_pixel[2], bgr_pixel[1], bgr_pixel[0])
            hex_colors.append(hex_color)

        if V > 180 and S > 100:
            dom = "bright"
        elif V > 180 and S <= 100:
            dom = "neutral"
        elif V > 80:
            dom = "neutral"
        else:
            dom = "dark"
            
        return dom, hex_colors, V, S

    def _extract_contrast(self, img_gray, mask):
        masked_pixels = img_gray[mask > 0]
        if len(masked_pixels) < 10:
            return "low", 0.0
            
        std = np.std(masked_pixels)
        
        if std > 65:
            return "high", std
        elif std > 32:
            return "medium", std
        else:
            return "low", std

    def _extract_texture(self, img_gray, mask):
        lbp = local_binary_pattern(img_gray, P=8, R=1, method="uniform")
        lbp_masked = lbp[mask > 0]
        
        if len(lbp_masked) < 10:
            return "light", 0.0
            
        hist, _ = np.histogram(lbp_masked, bins=10, range=(0, 10))
        hist = hist / (hist.sum() + 1e-10)
        entropy = -np.sum(hist * np.log2(hist + 1e-10))
        
        if entropy > 2.8:
            return "heavy", entropy
        else:
            return "light", entropy

    def _extract_silhouette(self, mask, body_info, image_width):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return "medium", 0.0, 0.0
            
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        if h == 0:
            return "medium", 0.0, 0.0
            
        ratio = w / float(h)
        contour_area = cv2.contourArea(largest_contour)
        bounding_rect_area = w * h
        solidity = contour_area / float(bounding_rect_area) if bounding_rect_area > 0 else 0
        
        torso_ratio = 0
        if body_info and "shoulder_width" in body_info:
            torso_ratio = body_info["shoulder_width"] / float(image_width)
            
        if ratio < 0.45 and solidity > 0.75:
            return "slim", ratio, solidity
        if ratio > 0.65 or solidity < 0.60 or torso_ratio > 0.5:
            return "bulky", ratio, solidity
            
        return "medium", ratio, solidity

if __name__ == "__main__":
    print("FeatureExtractor loaded.")
