import cv2
import numpy as np
from pathlib import Path
from sklearn.cluster import KMeans
from skimage.feature import local_binary_pattern
from scipy.stats import entropy

class GarmentProcessor:
    """
    Analyzes garment visual features: Color, Contrast, Texture, and Type.
    """
    def __init__(self):
        pass

    def process(self, image_path):
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Could not read image at {image_path}")
        
        # 1. Dominant Color Extraction (K-Means)
        dominant_color = self._extract_dominant_color(image)
        
        # 2. Contrast Analysis
        contrast_score = self._calculate_contrast(image)
        
        # 3. Texture Analysis (LBP)
        texture_density = self._analyze_texture(image)
        
        # 4. Garment Type Identification
        garment_type = self._identify_type(image_path.name)

        return {
            "dominant_color": dominant_color,
            "contrast": contrast_score,
            "texture": texture_density,
            "type": garment_type
        }

    def _extract_dominant_color(self, image):
        """
        Algorithm:
        1. Convert image to RGB/HSV color space
        2. Flatten pixel array into a 1D list of vectors
        3. Apply K-Means clustering to partition the color space
        4. Identify the cluster with the largest population
        5. Return the centroid of that cluster as the dominant color
        """
        # Resize for speed
        pixels = cv2.resize(image, (100, 100)).reshape(-1, 3)
        kmeans = KMeans(n_clusters=3, n_init=10)
        kmeans.fit(pixels)
        
        # Find the most frequent cluster
        counts = np.bincount(kmeans.labels_)
        dominant = kmeans.cluster_centers_[np.argmax(counts)]
        
        # Convert BGR to RGB for output
        return [int(c) for c in dominant[::-1]]

    def _calculate_contrast(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        std_dev = np.std(gray)
        if std_dev > 60: return "High"
        if std_dev > 30: return "Medium"
        return "Low"

    def _analyze_texture(self, image):
        """
        LBP Algorithm:
        1. Compare each pixel with its P neighboring pixels at radius R.
        2. Generate a binary pattern (1 if neighbor >= center, 0 otherwise).
        3. Convert the binary pattern to a decimal descriptor.
        4. Calculate entropy of the descriptor histogram to measure texture density.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # LBP parameters
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(gray, n_points, radius, method='uniform')
        
        # Calculate entropy of LBP histogram
        hist, _ = np.histogram(lbp.ravel(), bins=np.arange(0, n_points + 3), range=(0, n_points + 2))
        hist = hist.astype("float")
        hist /= (hist.sum() + 1e-7)
        
        ent = entropy(hist)
        if ent > 2.5: return "Heavy / Patterned"
        return "Smooth / Solid"

    def _identify_type(self, filename):
        name = filename.lower()
        if any(k in name for k in ["shirt", "top", "tshirt", "blouse", "jacket"]):
            return "Top"
        if any(k in name for k in ["pants", "jeans", "trouser", "skirt"]):
            return "Bottom"
        if "dress" in name:
            return "Dress"
        return "Unknown"

if __name__ == "__main__":
    # Test execution
    processor = GarmentProcessor()
    test_img = Path(__file__).parent.parent / "data" / "cloth" / "cloth_001.jpg"
    
    if test_img.exists():
        print(f"Analyzing {test_img}...")
        features = processor.process(test_img)
        print("Features Extracted:")
        for k, v in features.items():
            print(f"  {k.replace('_', ' ').title()}: {v}")
    else:
        print("Please ensure data/cloth/cloth_001.jpg exists for testing.")
