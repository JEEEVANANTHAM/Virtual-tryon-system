import cv2
import numpy as np
from PIL import Image

class QualityChecker:
    """
    Automated Quality Scorer for Virtual Try-On.
    Scores results (0-100) on 5 dimensions.
    """
    def __init__(self):
        pass

    def evaluate(self, result_path, original_person_path, original_cloth_path):
        """
        Computes 5 metrics and returns a summary.
        """
        res = cv2.imread(str(result_path))
        pers = cv2.imread(str(original_person_path))
        cloth = cv2.imread(str(original_cloth_path))
        
        if res is None or pers is None or cloth is None:
            return {"score": 0, "grade": "FAIL"}

        scores = {
            "sharpness": self._check_sharpness(res),
            "color_match": self._check_color_match(res, cloth),
            "artifact_score": self._check_artifacts(res),
            "face_preservation": self._check_face_preservation(res, pers),
            "coverage": self._check_coverage(res, pers)
        }
        
        avg_score = sum(scores.values()) / len(scores)
        grade = "GOOD" if avg_score >= 70 else "OK" if avg_score >= 50 else "POOR"
        
        return {
            "total_score": round(avg_score, 1),
            "grade": grade,
            "metrics": scores
        }

    def _check_sharpness(self, img):
        # Laplacian variance: higher is sharper
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        var = cv2.Laplacian(gray, cv2.CV_64F).var()
        return min(100, var / 5.0)

    def _check_color_match(self, result, cloth):
        # Compare dominant hue in HSV
        res_hsv = cv2.cvtColor(result, cv2.COLOR_BGR2HSV)
        clo_hsv = cv2.cvtColor(cloth, cv2.COLOR_BGR2HSV)
        
        res_hue = res_hsv[:, :, 0].mean()
        clo_hue = clo_hsv[:, :, 0].mean()
        
        diff = min(abs(res_hue - clo_hue), 180 - abs(res_hue - clo_hue))
        return max(0, 100 - diff * 2)

    def _check_artifacts(self, img):
        # Check for extreme intensities (overexposed/underexposed)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        dark = np.mean(gray < 20)
        bright = np.mean(gray > 240)
        return max(0, 100 - (dark + bright) * 500)

    def _check_face_preservation(self, result, person):
        # Compare top 20% of images
        h = result.shape[0]
        f_res = result[0:int(h*0.2), :]
        f_per = person[0:int(h*0.2), :]
        
        f_res = cv2.resize(f_res, (200, 200))
        f_per = cv2.resize(f_per, (200, 200))
        
        diff = np.mean(np.abs(f_res.astype(float) - f_per.astype(float)))
        return max(0, 100 - diff)

    def _check_coverage(self, result, person):
        # Compare visual complexity (std dev)
        r_std = np.std(result)
        p_std = np.std(person)
        ratio = min(r_std, p_std) / max(r_std, p_std)
        return ratio * 100

if __name__ == "__main__":
    print("QualityChecker loaded.")
