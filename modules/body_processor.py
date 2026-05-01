import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
from pathlib import Path
import urllib.request
import os

class BodyProcessor:
    """
    Handles human pose estimation using MediaPipe Tasks API.
    """
    def __init__(self):
        # Path to the task model
        self.model_path = Path(__file__).parent / "pose_landmarker.task"
        
        # Download if missing
        if not self.model_path.exists():
            print("Downloading pose_landmarker.task model...")
            url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/1/pose_landmarker_heavy.task"
            urllib.request.urlretrieve(url, self.model_path)
            print("Download complete.")

        # Initialize detector
        base_options = python.BaseOptions(model_asset_path=str(self.model_path))
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            output_segmentation_masks=True
        )
        self.detector = vision.PoseLandmarker.create_from_options(options)

    def process(self, image_path):
        image_cv = cv2.imread(str(image_path))
        if image_cv is None:
            raise ValueError(f"Could not read image at {image_path}")
        
        h, w, _ = image_cv.shape
        # Convert to MediaPipe Image
        image_rgb = cv2.cvtColor(image_cv, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

        # Detect
        detection_result = self.detector.detect(mp_image)

        if not detection_result.pose_landmarks:
            return None

        # Landmarks are in normalized coordinates
        # We take the first person detected
        landmarks = detection_result.pose_landmarks[0]

        # Map to pixels (using same indices as legacy API)
        # MediaPipe Pose indices: 11: L_SHOULDER, 12: R_SHOULDER, 23: L_HIP, 24: R_HIP
        data = {
            "left_shoulder": self._get_pixel_coords(landmarks[11], w, h),
            "right_shoulder": self._get_pixel_coords(landmarks[12], w, h),
            "left_hip": self._get_pixel_coords(landmarks[23], w, h),
            "right_hip": self._get_pixel_coords(landmarks[24], w, h),
            "left_elbow": self._get_pixel_coords(landmarks[13], w, h),
            "right_elbow": self._get_pixel_coords(landmarks[14], w, h),
        }

        # Calculate Geometry
        # Midpoint calculation for shoulders and hips
        data["shoulder_midpoint"] = (
            (data["left_shoulder"][0] + data["right_shoulder"][0]) // 2,
            (data["left_shoulder"][1] + data["right_shoulder"][1]) // 2
        )
        data["hip_midpoint"] = (
            (data["left_hip"][0] + data["right_hip"][0]) // 2,
            (data["left_hip"][1] + data["right_hip"][1]) // 2
        )
        
        # Shoulder width: |x_right - x_left|
        data["shoulder_width"] = abs(data["right_shoulder"][0] - data["left_shoulder"][0])
        # Torso height: |y_hip - y_shoulder|
        data["torso_height"] = abs(data["left_hip"][1] - data["left_shoulder"][1])
        data["center_x"] = data["shoulder_midpoint"][0]

        return data, landmarks

    def _get_pixel_coords(self, landmark, w, h):
        return (int(landmark.x * w), int(landmark.y * h))

    def visualize(self, image_path, landmarks, output_path):
        # Simplified drawing logic since legacy utils might be missing
        image = cv2.imread(str(image_path))
        h, w, _ = image.shape
        for lm in landmarks:
            px, py = int(lm.x * w), int(lm.y * h)
            cv2.circle(image, (px, py), 5, (0, 255, 0), -1)
        
        # Draw some connections manually for visualization
        # Shoulders (11-12)
        p1 = self._get_pixel_coords(landmarks[11], w, h)
        p2 = self._get_pixel_coords(landmarks[12], w, h)
        cv2.line(image, p1, p2, (255, 0, 0), 2)
        
        cv2.imwrite(str(output_path), image)
        return output_path

if __name__ == "__main__":
    processor = BodyProcessor()
    # ... same test logic
