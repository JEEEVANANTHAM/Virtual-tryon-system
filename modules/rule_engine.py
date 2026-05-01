class RuleEngine:
    def __init__(self):
        self.rules = self._load_rules()

    def _load_rules(self):
        rules = [
            # UNIVERSAL OVERRIDE RULES
            {"id": 34, "priority": 1, "conditions": {"color_dominance": "bright", "contrast_level": "high", "texture_density": "heavy", "occasion": ["interview", "office"]}, "verdict": "AVOID", "reason": "This combination of vivid color, strong contrast, and busy texture is too visually overwhelming for professional settings", "confidence": 0.9},
            {"id": 35, "priority": 2, "conditions": {"color_dominance": "dark", "contrast_level": "low", "texture_density": "light", "silhouette_perception": "slim", "occasion": ["interview", "office"]}, "verdict": "SUITABLE", "reason": "This classic combination is universally professional", "confidence": 0.95},
            {"id": 36, "priority": 3, "conditions": {"color_dominance": "neutral", "contrast_level": "low", "texture_density": "light", "occasion": ["interview", "office"]}, "verdict": "SUITABLE", "reason": "Understated neutral clothing is always safe for professional occasions", "confidence": 0.85},

            # INTERVIEW RULES
            {"id": 1, "priority": 10, "conditions": {"color_dominance": "bright", "contrast_level": "high", "occasion": "interview"}, "verdict": "AVOID", "reason": "Bright colors with high contrast patterns are too distracting for interviews", "confidence": 0.85},
            {"id": 2, "priority": 11, "conditions": {"color_dominance": "bright", "texture_density": "heavy", "occasion": "interview"}, "verdict": "AVOID", "reason": "Heavy textured bright clothing feels casual, not professional", "confidence": 0.8},
            {"id": 3, "priority": 12, "conditions": {"color_dominance": "neutral", "contrast_level": "low", "texture_density": "light", "silhouette_perception": "slim", "occasion": "interview"}, "verdict": "SUITABLE", "reason": "Clean neutral tones with minimal texture project professionalism", "confidence": 0.9},
            {"id": 4, "priority": 13, "conditions": {"color_dominance": "dark", "contrast_level": "low", "texture_density": "light", "occasion": "interview"}, "verdict": "SUITABLE", "reason": "Dark solid colors convey authority and seriousness", "confidence": 0.9},
            {"id": 5, "priority": 14, "conditions": {"color_dominance": "neutral", "contrast_level": "medium", "occasion": "interview"}, "verdict": "ACCEPTABLE", "reason": "Neutral tones are generally interview-safe though subtle patterns may distract", "confidence": 0.7},
            {"id": 6, "priority": 15, "conditions": {"texture_density": "heavy", "occasion": "interview"}, "verdict": "AVOID", "reason": "Heavy textures like knits or embroidery look too casual for interviews", "confidence": 0.75},
            {"id": 7, "priority": 16, "conditions": {"silhouette_perception": "bulky", "occasion": "interview"}, "verdict": "AVOID", "reason": "Oversized or baggy silhouettes appear unprofessional in interviews", "confidence": 0.8},
            {"id": 8, "priority": 17, "conditions": {"color_dominance": "dark", "silhouette_perception": "slim", "occasion": "interview"}, "verdict": "SUITABLE", "reason": "Dark slim-fit garments are a classic professional choice", "confidence": 0.85},

            # OFFICE RULES
            {"id": 9, "priority": 20, "conditions": {"color_dominance": "bright", "contrast_level": "high", "occasion": "office"}, "verdict": "AVOID", "reason": "Very bright patterned clothing is too casual for most workplaces", "confidence": 0.8},
            {"id": 10, "priority": 21, "conditions": {"color_dominance": "neutral", "contrast_level": "low", "occasion": "office"}, "verdict": "SUITABLE", "reason": "Neutral low-contrast clothing is office-appropriate and versatile", "confidence": 0.85},
            {"id": 11, "priority": 22, "conditions": {"color_dominance": "bright", "contrast_level": "low", "occasion": "office"}, "verdict": "ACCEPTABLE", "reason": "Solid bright colors can work in creative offices but may not suit conservative environments", "confidence": 0.65},
            {"id": 12, "priority": 23, "conditions": {"color_dominance": "dark", "texture_density": "light", "occasion": "office"}, "verdict": "SUITABLE", "reason": "Dark solid tones maintain a professional workplace appearance", "confidence": 0.85},
            {"id": 13, "priority": 24, "conditions": {"texture_density": "heavy", "contrast_level": "high", "occasion": "office"}, "verdict": "AVOID", "reason": "Bold textured patterns are distracting in professional settings", "confidence": 0.8},
            {"id": 14, "priority": 25, "conditions": {"silhouette_perception": "slim", "color_dominance": "neutral", "occasion": "office"}, "verdict": "SUITABLE", "reason": "Slim neutral garments project a polished office look", "confidence": 0.8},
            {"id": 15, "priority": 26, "conditions": {"silhouette_perception": "bulky", "color_dominance": "dark", "occasion": "office"}, "verdict": "ACCEPTABLE", "reason": "Dark oversized pieces can work in casual offices but avoid for meetings", "confidence": 0.65},

            # PARTY RULES
            {"id": 16, "priority": 30, "conditions": {"color_dominance": "bright", "contrast_level": "high", "occasion": "party"}, "verdict": "SUITABLE", "reason": "Bold bright patterns are eye-catching and perfect for parties", "confidence": 0.85},
            {"id": 17, "priority": 31, "conditions": {"color_dominance": "bright", "texture_density": "heavy", "occasion": "party"}, "verdict": "SUITABLE", "reason": "Vibrant textured clothing makes a great statement at social events", "confidence": 0.8},
            {"id": 18, "priority": 32, "conditions": {"color_dominance": "dark", "contrast_level": "low", "texture_density": "light", "occasion": "party"}, "verdict": "ACCEPTABLE", "reason": "Dark solid clothing is safe but may feel understated for a party", "confidence": 0.6},
            {"id": 19, "priority": 33, "conditions": {"color_dominance": "neutral", "contrast_level": "low", "texture_density": "light", "occasion": "party"}, "verdict": "AVOID", "reason": "Plain neutral clothing blends into the background at social gatherings", "confidence": 0.75},
            {"id": 20, "priority": 34, "conditions": {"silhouette_perception": "slim", "color_dominance": "bright", "occasion": "party"}, "verdict": "SUITABLE", "reason": "Fitted bright clothing creates a confident party look", "confidence": 0.85},
            {"id": 21, "priority": 35, "conditions": {"color_dominance": "dark", "contrast_level": "high", "occasion": "party"}, "verdict": "SUITABLE", "reason": "Dark garments with bold patterns or details look sophisticated at events", "confidence": 0.8},

            # CASUAL RULES
            {"id": 22, "priority": 40, "conditions": {"color_dominance": "bright", "contrast_level": "high", "occasion": "casual"}, "verdict": "SUITABLE", "reason": "Fun expressive clothing is perfect for everyday casual wear", "confidence": 0.85},
            {"id": 23, "priority": 41, "conditions": {"color_dominance": "neutral", "occasion": "casual"}, "verdict": "SUITABLE", "reason": "Neutral tones are effortlessly versatile for casual occasions", "confidence": 0.9},
            {"id": 24, "priority": 42, "conditions": {"color_dominance": "dark", "texture_density": "heavy", "occasion": "casual"}, "verdict": "SUITABLE", "reason": "Textured dark pieces are stylish and comfortable for everyday wear", "confidence": 0.8},
            {"id": 25, "priority": 43, "conditions": {"silhouette_perception": "bulky", "occasion": "casual"}, "verdict": "SUITABLE", "reason": "Relaxed fits are ideal for casual comfort", "confidence": 0.85},
            {"id": 26, "priority": 44, "conditions": {"color_dominance": "bright", "texture_density": "heavy", "occasion": "casual"}, "verdict": "SUITABLE", "reason": "Bold textured clothing expresses personality in casual settings", "confidence": 0.8},
            {"id": 27, "priority": 45, "conditions": {"contrast_level": "low", "texture_density": "light", "occasion": "casual"}, "verdict": "ACCEPTABLE", "reason": "Simple plain garments work casually but may lack visual interest", "confidence": 0.7},

            # OUTDOOR RULES
            {"id": 28, "priority": 50, "conditions": {"color_dominance": "bright", "contrast_level": "high", "occasion": "outdoor"}, "verdict": "SUITABLE", "reason": "Bright patterns are practical and cheerful for outdoor activities", "confidence": 0.8},
            {"id": 29, "priority": 51, "conditions": {"color_dominance": "dark", "texture_density": "heavy", "occasion": "outdoor"}, "verdict": "AVOID", "reason": "Dark heavy fabrics absorb heat and feel uncomfortable outdoors", "confidence": 0.85},
            {"id": 30, "priority": 52, "conditions": {"color_dominance": "neutral", "contrast_level": "medium", "occasion": "outdoor"}, "verdict": "SUITABLE", "reason": "Natural neutral tones blend well with outdoor environments", "confidence": 0.85},
            {"id": 31, "priority": 53, "conditions": {"color_dominance": "bright", "texture_density": "light", "occasion": "outdoor"}, "verdict": "SUITABLE", "reason": "Light bright fabrics keep you cool and visible outdoors", "confidence": 0.85},
            {"id": 32, "priority": 54, "conditions": {"silhouette_perception": "slim", "color_dominance": "neutral", "occasion": "outdoor"}, "verdict": "SUITABLE", "reason": "Fitted neutral clothing allows free movement outdoors", "confidence": 0.8},
            {"id": 33, "priority": 55, "conditions": {"silhouette_perception": "bulky", "occasion": "outdoor"}, "verdict": "ACCEPTABLE", "reason": "Loose clothing gives freedom of movement but may catch on things", "confidence": 0.7},

            # DEFAULT RULES
            {"id": 37, "priority": 100, "conditions": {"occasion": "interview"}, "verdict": "ACCEPTABLE", "reason": "Suitable if you keep it simple and professional", "confidence": 0.3},
            {"id": 38, "priority": 101, "conditions": {"occasion": "office"}, "verdict": "ACCEPTABLE", "reason": "Generally acceptable for most workplace environments", "confidence": 0.4},
            {"id": 39, "priority": 102, "conditions": {"occasion": "party"}, "verdict": "SUITABLE", "reason": "Most clothing styles work for casual social events", "confidence": 0.5},
            {"id": 40, "priority": 103, "conditions": {"occasion": "casual"}, "verdict": "SUITABLE", "reason": "Casual occasions accept most clothing choices", "confidence": 0.6},
            {"id": 41, "priority": 104, "conditions": {"occasion": "outdoor"}, "verdict": "SUITABLE", "reason": "Most comfortable clothing works for outdoors", "confidence": 0.5},
            {"id": 99, "priority": 999, "conditions": {}, "verdict": "ACCEPTABLE", "reason": "Default fallback", "confidence": 0.1}
        ]
        
        # Ensure rules are sorted by priority
        rules.sort(key=lambda r: r["priority"])
        return rules

    def evaluate(self, features_dict, occasion):
        matched_rules = []

        for rule in self.rules:
            match = True
            conds = rule.get("conditions", {})
            
            for key, val in conds.items():
                if key == "occasion":
                    if val is None:
                        continue
                    if isinstance(val, list):
                        if occasion not in val:
                            match = False
                            break
                    elif isinstance(val, str):
                        if occasion != val:
                            match = False
                            break
                else:
                    feat_val = features_dict.get(key)
                    if val is not None and feat_val != val:
                        match = False
                        break
                        
            if match:
                matched_rules.append(rule)

        if not matched_rules:
            # Fallback if somehow no rules matched
            return {
                "verdict": "ACCEPTABLE",
                "confidence": 0.1,
                "matched_rules": [],
                "primary_reason": "Default acceptable verdict",
                "all_reasons": ["Default acceptable verdict"]
            }

        # The final verdict is from the highest priority matched rule (first in the list)
        top_rule = matched_rules[0]
        final_verdict = top_rule["verdict"]

        # Calculate confidence
        conds = top_rule.get("conditions", {})
        features_used = sum(1 for k in conds if k != "occasion" and conds[k] is not None)
        base_confidence = features_used / 4.0
        
        # Check rule agreement
        verdicts = [r["verdict"] for r in matched_rules]
        if len(verdicts) > 1:
            if all(v == final_verdict for v in verdicts):
                base_confidence += 0.2
            else:
                base_confidence -= 0.2

        overall_confidence = max(0.1, min(1.0, base_confidence))

        all_reasons = [r["reason"] for r in matched_rules]

        return {
            "verdict": final_verdict,
            "confidence": overall_confidence,
            "matched_rules": matched_rules,
            "primary_reason": top_rule["reason"],
            "all_reasons": all_reasons
        }

    def get_rules_for_occasion(self, occasion):
        res = []
        for r in self.rules:
            cond_occ = r.get("conditions", {}).get("occasion", None)
            if cond_occ is None or (isinstance(cond_occ, list) and occasion in cond_occ) or (isinstance(cond_occ, str) and occasion == cond_occ):
                res.append(r)
        return res

if __name__ == "__main__":
    eng = RuleEngine()
    test_features = {"color_dominance": "bright", "contrast_level": "high", "texture_density": "light", "silhouette_perception": "medium"}
    res = eng.evaluate(test_features, "interview")
    print(res)
    assert res["verdict"] == "AVOID"
    print("RuleEngine loaded.")
