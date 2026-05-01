import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator
from pathlib import Path

class ClothWarper:
    """
    Advanced Geometric Warping Module with Aggressive Background Removal.
    Targets Green Screens and varied backgrounds via corner-sampling.
    """
    def __init__(self):
        pass

    def extract_cloth_keypoints(self, cloth_img):
        """
        Aggressively removes background and finds 6 precise anchor points.
        """
        if isinstance(cloth_img, Image.Image):
            cloth_cv = cv2.cvtColor(np.array(cloth_img), cv2.COLOR_RGB2BGR)
        else:
            cloth_cv = cloth_img
            
        h, w = cloth_cv.shape[:2]
        
        # 1. DUAL-STAGE BACKGROUND REMOVAL
        hsv = cv2.cvtColor(cloth_cv, cv2.COLOR_BGR2HSV)
        
        # Stage A: Aggressive Green-Screen Removal (Wide Range)
        lower_green = np.array([30, 30, 30])
        upper_green = np.array([90, 255, 255])
        green_mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Stage B: Corner-Sampler (Remove whatever is at the edges)
        # Sample 4 corners
        corners = [
            cloth_cv[2, 2], cloth_cv[2, w-3],
            cloth_cv[h-3, 2], cloth_cv[h-3, w-3]
        ]
        corner_mask = np.zeros((h, w), dtype=np.uint8)
        for c_color in corners:
            # Create mask for pixels similar to this corner color
            diff = np.abs(cloth_cv.astype(np.int16) - c_color.astype(np.int16))
            c_m = np.all(diff < 40, axis=2).astype(np.uint8) * 255
            corner_mask = cv2.bitwise_or(corner_mask, c_m)
            
        # Combine BG masks
        bg_mask = cv2.bitwise_or(green_mask, corner_mask)
        
        # Invert to get the garment
        mask = cv2.bitwise_not(bg_mask)
        
        # Cleanup: Remove small specks and fill holes
        kernel = np.ones((5,5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        coords = np.argwhere(mask > 128)
        if len(coords) == 0:
            return None
            
        y_min, x_min = coords.min(axis=0)
        y_max, x_max = coords.max(axis=0)
        
        cw = x_max - x_min
        ch = y_max - y_min
        mid_x = x_min + cw // 2
        mid_y = y_min + ch // 2
        
        # Garment Type Detection
        garment_type = "upper"
        if ch / cw > 1.3:
            garment_type = "lower"
            
        # Keypoints (Slightly inset for safety)
        inset_w = int(cw * 0.12)
        inset_h = int(ch * 0.08)
        
        return {
            "type": garment_type,
            "mask": mask,
            "pts": {
                "top_mid": (mid_x, y_min + int(ch * 0.05)),
                "top_left": (x_min + inset_w, y_min + inset_h),
                "top_right": (x_max - inset_w, y_min + inset_h),
                "bottom_left": (x_min + inset_w, y_max - int(ch * 0.05)),
                "bottom_right": (x_max - inset_w, y_max - int(ch * 0.05)),
                "center": (mid_x, mid_y)
            }
        }

    def body_kp_to_cloth_targets(self, body_data, garment_type):
        """
        Maps body landmarks to cloth targets for warping.
        """
        if garment_type == "lower":
            lh = body_data["left_hip"]
            rh = body_data["right_hip"]
            # Map bottom to mid-thigh/knee
            lk = body_data.get("left_knee", (lh[0], lh[1] + 250))
            rk = body_data.get("right_knee", (rh[0], rh[1] + 250))
            
            return {
                "top_mid": ((lh[0] + rh[0]) // 2, (lh[1] + rh[1]) // 2),
                "top_left": lh,
                "top_right": rh,
                "bottom_left": lk,
                "bottom_right": rk,
                "center": ((lh[0] + rh[0]) // 2, (lh[1] + lk[1]) // 2)
            }
        else:
            ls = body_data["left_shoulder"]
            rs = body_data["right_shoulder"]
            lh = body_data["left_hip"]
            rh = body_data["right_hip"]
            neck = ((ls[0] + rs[0]) // 2, (ls[1] + rs[1]) // 2 - 15)
            
            return {
                "top_mid": neck,
                "top_left": ls,
                "top_right": rs,
                "bottom_left": lh,
                "bottom_right": rh,
                "center": (body_data["center_x"], (ls[1] + lh[1]) // 2)
            }

    def warp(self, cloth_img, cloth_kp_data, body_target_kp, target_size):
        tw, th = target_size
        img_np = np.array(cloth_img.convert("RGB"))
        
        # PRE-VAPORIZE: Completely remove background BEFORE we stretch it
        mask = cloth_kp_data["mask"]
        img_np[mask == 0] = [255, 255, 255] # White Background
        
        cloth_kp = cloth_kp_data["pts"]
        src_pts, dst_pts = self._get_point_pairs(cloth_kp, body_target_kp)
        
        # TPS Warp
        warped_np = self._tps_warp(img_np, src_pts, dst_pts, (th, tw))
        
        # Generate Warped Mask (Targeting the White BG we just set)
        gray = cv2.cvtColor(warped_np, cv2.COLOR_RGB2GRAY)
        _, final_mask = cv2.threshold(gray, 253, 255, cv2.THRESH_BINARY_INV)
        
        # Erode mask to hide any remaining thin border lines
        kernel = np.ones((3,3), np.uint8)
        final_mask = cv2.erode(final_mask, kernel, iterations=1)
        
        return Image.fromarray(warped_np), Image.fromarray(final_mask)

    def _tps_warp(self, img, src_pts, dst_pts, size):
        h, w = size
        interp_x = RBFInterpolator(dst_pts, src_pts[:, 0], kernel="thin_plate_spline")
        interp_y = RBFInterpolator(dst_pts, src_pts[:, 1], kernel="thin_plate_spline")
        
        grid_y, grid_x = np.mgrid[0:h, 0:w]
        eval_pts = np.vstack([grid_x.ravel(), grid_y.ravel()]).T
        
        map_x = interp_x(eval_pts).reshape(h, w).astype(np.float32)
        map_y = interp_y(eval_pts).reshape(h, w).astype(np.float32)
        
        # Use White for border pixels
        warped = cv2.remap(img, map_x, map_y, interpolation=cv2.INTER_LANCZOS4, borderValue=(255, 255, 255))
        return warped

    def _get_point_pairs(self, cloth_kp, body_kp):
        order = ["top_mid", "top_left", "top_right", "bottom_left", "bottom_right", "center"]
        src = np.array([cloth_kp[k] for k in order])
        dst = np.array([body_kp[k] for k in order])
        return src, dst
