import json
from datetime import datetime
from pathlib import Path
from .feature_extractor import FeatureExtractor
from .rule_engine import RuleEngine
from .explainer import Explainer

class SuitabilityAnalyzer:
    def __init__(self):
        self.extractor = FeatureExtractor()
        self.rules = RuleEngine()
        self.explainer = Explainer()

    def analyze(self, tryon_image_path, occasion, upper_mask=None, body_info=None):
        features = self.extractor.extract(tryon_image_path, upper_mask, body_info)
        rule_result = self.rules.evaluate(features, occasion)
        explanation = self.explainer.explain(features, rule_result, occasion)
        
        verdict = rule_result["verdict"]
        confidence = rule_result.get("confidence", 0.5)
        
        # Calculate numerical score
        if verdict == "SUITABLE":
            score = 85 + confidence * 15
        elif verdict == "ACCEPTABLE":
            score = 55 + confidence * 15
        else:
            score = 10 + confidence * 20
            
        score = max(0, min(100, score))
        
        result = {
            "verdict": verdict,
            "occasion_score": round(score, 1),
            "confidence": round(confidence, 2),
            "features": features,
            "explanation": explanation,
            "matched_rules": rule_result["matched_rules"],
            "timestamp": datetime.now().isoformat()
        }
        
        return result

    def analyze_batch(self, image_paths, occasions, masks=None, body_infos=None):
        results = []
        for i, path in enumerate(image_paths):
            occ = occasions[i] if isinstance(occasions, list) else occasions
            mask = masks[i] if masks else None
            b_info = body_infos[i] if body_infos else None
            
            res = self.analyze(path, occ, mask, b_info)
            results.append(res)
            
        return results

    def save_result(self, result, output_path):
        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        
        def convert_types(obj):
            if isinstance(obj, list):
                return [convert_types(i) for i in obj]
            if isinstance(obj, dict):
                return {k: convert_types(v) for k, v in obj.items()}
            return obj
            
        clean_result = convert_types(result)
        
        with open(out_file, "w") as f:
            json.dump(clean_result, f, indent=4)
            
if __name__ == "__main__":
    print("SuitabilityAnalyzer loaded.")
