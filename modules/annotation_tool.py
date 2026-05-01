import csv
import json
import os
from pathlib import Path
from datetime import datetime

class AnnotationTool:
    def __init__(self, analyzer, output_csv="data/annotations.csv"):
        self.analyzer = analyzer
        self.output_csv = Path(__file__).parent.parent / output_csv
        self.output_csv.parent.mkdir(parents=True, exist_ok=True)
        self.annotated_files = set()
        
        # Load already annotated
        if self.output_csv.exists():
            with open(self.output_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    self.annotated_files.add((row["image_path"], row["occasion"]))

    def run(self, image_dir, occasions_list, n=100):
        print("\n=== STARTING ANNOTATION SESSION ===")
        print("Type 'q' at any time to quit securely.")
        
        image_dir = Path(image_dir)
        images = list(image_dir.glob("*.jpg"))
        images = [i for i in images if "warped" not in i.name and "composed" not in i.name and "mask" not in i.name]
        
        count = 0
        correct = 0
        total = 0
        
        if self.output_csv.exists():
            with open(self.output_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    total += 1
                    if row["agreement"] == "1":
                        correct += 1

        for img_path in images:
            if count >= n:
                break
                
            for occ in occasions_list:
                if str(img_path) == str(self.output_csv):
                    continue
                    
                combo_key = (str(img_path), occ)
                if combo_key in self.annotated_files:
                    continue
                    
                # Get system prediction
                try:
                    result = self.analyzer.analyze(img_path, occ)
                except Exception as e:
                    print(f"Error processing {img_path}: {e}")
                    continue
                    
                verdict, reason, to_quit = self._show_image_info(img_path, result, occ)
                if to_quit:
                    print("\nQuitting... Progress saved.")
                    return
                    
                sys_v = result["verdict"]
                
                # S = SUITABLE, A = ACCEPTABLE, X = AVOID
                human_v = ""
                if verdict.lower() == 's':
                    human_v = "SUITABLE"
                elif verdict.lower() == 'a':
                    human_v = "ACCEPTABLE"
                elif verdict.lower() == 'x':
                    human_v = "AVOID"
                else:
                    human_v = "UNKNOWN"
                    
                agreement = 1 if human_v == sys_v else 0
                
                if human_v != "UNKNOWN":
                    self._save_row({
                        "image_id": img_path.stem,
                        "image_path": str(img_path),
                        "occasion": occ,
                        "system_verdict": sys_v,
                        "human_verdict": human_v,
                        "human_reason": reason,
                        "color_dominance": result["features"]["color_dominance"],
                        "contrast_level": result["features"]["contrast_level"],
                        "texture_density": result["features"]["texture_density"],
                        "silhouette_perception": result["features"]["silhouette_perception"],
                        "annotated_at": datetime.now().isoformat(),
                        "agreement": agreement
                    })
                    
                    self.annotated_files.add(combo_key)
                    count += 1
                    total += 1
                    if agreement == 1:
                        correct += 1
                        
                    print(f"-> Saved! Agreement so far: {int((correct/total)*100)}% ({correct}/{total})")
                
    def _show_image_info(self, image_path, result, occasion):
        print(f"\n--- Image: {image_path.name} | Occasion: {occasion.upper()} ---")
        feats = result["features"]
        print(f"Features  : Color={feats['color_dominance']}, Contrast={feats['contrast_level']}, Texture={feats['texture_density']}, Silhouette={feats['silhouette_perception']}")
        print(f"System    : {result['verdict']} -> {result['explanation']['short']}")
        
        print("\nYour verdict?")
        print("[S] Suitable  |  [A] Acceptable  |  [X] Avoid  |  [Q] Quit")
        while True:
            v = input("Verdict> ").strip().lower()
            if v in ['s', 'a', 'x', 'q']:
                break
            print("Invalid input. Use S, A, X, or Q.")
            
        if v == 'q':
            return None, None, True
            
        reason = input("Reason (optional)> ").strip()
        return v, reason, False

    def _save_row(self, row_dict):
        file_exists = self.output_csv.exists()
        with open(self.output_csv, "a", newline='', encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(row_dict.keys()))
            if not file_exists:
                writer.writeheader()
            writer.writerow(row_dict)

if __name__ == "__main__":
    from modules.suitability_analyzer import SuitabilityAnalyzer
    # Just to load
    a = AnnotationTool(SuitabilityAnalyzer())
    print("AnnotationTool loaded.")
