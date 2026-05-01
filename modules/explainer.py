class Explainer:
    def __init__(self):
        pass

    def explain(self, features, rule_result, occasion):
        verdict = rule_result.get("verdict", "ACCEPTABLE")
        primary_reason = rule_result.get("primary_reason", "No specific reason.")
        all_reasons = rule_result.get("all_reasons", [])
        
        # 1. Verdict Summary Line
        summary_line = ""
        short_line = ""
        if verdict == "SUITABLE":
            summary_line = f"Great choice for {occasion}!"
            short_line = f"SUITABLE - {primary_reason}"
        elif verdict == "ACCEPTABLE":
            summary_line = f"This outfit works for {occasion} with some reservations."
            short_line = f"ACCEPTABLE - {primary_reason}"
        else:
            summary_line = f"We recommend avoiding this for {occasion}."
            short_line = f"AVOID - {primary_reason}"

        # 2. Feature Description Sentences
        color = features.get("color_dominance")
        contrast = features.get("contrast_level")
        texture = features.get("texture_density")
        silhouette = features.get("silhouette_perception")
        raw = features.get("raw_values", {})
        
        v_val = int(raw.get("color_v", 0) / 255.0 * 100) if raw.get("color_v", 0) > 0 else 0
        std_val = raw.get("contrast_std", 0.0)
        ent_val = raw.get("lbp_entropy", 0.0)
        
        feature_lines = []
        
        if color == "bright":
            feature_lines.append(f"The outfit features vivid, eye-catching colors (brightness score: {v_val}%).")
        elif color == "neutral":
            feature_lines.append(f"The clothing shows neutral, understated tones (brightness score: {v_val}%).")
        elif color == "dark":
            feature_lines.append(f"The outfit uses dark, subdued colors (brightness score: {v_val}%).")
            
        if contrast == "high":
            feature_lines.append(f"Strong contrast patterns are clearly visible (variation: {std_val:.0f}).")
        elif contrast == "medium":
            feature_lines.append(f"Moderate contrast creates a balanced visual effect (variation: {std_val:.0f}).")
        elif contrast == "low":
            feature_lines.append(f"The clothing shows minimal contrast, appearing quite uniform (variation: {std_val:.0f}).")
            
        if texture == "heavy":
            feature_lines.append(f"Complex or busy texture patterns detected (texture complexity: {ent_val:.2f}).")
        elif texture == "light":
            feature_lines.append(f"Clean, smooth or minimally textured fabric detected (texture complexity: {ent_val:.2f}).")
            
        if silhouette == "slim":
            feature_lines.append("The outfit creates a fitted, structured silhouette.")
        elif silhouette == "medium":
            feature_lines.append("The outfit shows a standard regular fit.")
        elif silhouette == "bulky":
            feature_lines.append("The outfit has a loose, relaxed or oversized silhouette.")

        # 3. Rule Reasoning
        reason_lines = [f"Why: {primary_reason}"]
        if len(all_reasons) > 1:
            reason_lines.append(f"Also: {all_reasons[1]}")
        if len(all_reasons) > 2:
            reason_lines.append(f"Additionally: {all_reasons[2]}")
            
        # 4. Improvement Suggestions
        suggestions = self._generate_suggestions(features, verdict, occasion)
        
        if len(suggestions) == 0 and verdict != "SUITABLE":
            suggestions.append("Consider an alternative outfit style entirely.")

        # 5. Occasion Context
        context_line = self._occasion_context(occasion)
        
        # Build outputs
        medium_text = summary_line + "\n" + reason_lines[0]
        if suggestions:
            medium_text += "\nTip: " + suggestions[0]
            
        detailed_text = summary_line + "\n\n"
        detailed_text += context_line + "\n\n"
        detailed_text += "Features detected:\n- " + "\n- ".join(feature_lines) + "\n\n"
        detailed_text += "Analysis details:\n- " + "\n- ".join(reason_lines) + "\n\n"
        
        if suggestions:
            detailed_text += "Suggestions for improvement:\n- " + "\n- ".join(suggestions)

        return {
            "short": short_line,
            "medium": medium_text,
            "detailed": detailed_text,
            "suggestions": suggestions,
            "verdict": verdict,
            "confidence": rule_result.get("confidence", 0.0)
        }

    def _generate_suggestions(self, features, verdict, occasion):
        suggestions = []
        if verdict == "SUITABLE":
            return suggestions
            
        color = features.get("color_dominance")
        contrast = features.get("contrast_level")
        texture = features.get("texture_density")
        silhouette = features.get("silhouette_perception")
        
        if occasion in ["interview", "office"]:
            if color == "bright":
                suggestions.append("Consider switching to navy, charcoal, or dark grey tones for a professional setting.")
            if texture == "heavy":
                suggestions.append("Opt for smooth fabrics like cotton, silk, or fine wool blends instead of heavy textures.")
            if contrast == "high":
                suggestions.append("Look for solid colors or very subtle patterns instead of high contrast designs.")
            if silhouette == "bulky":
                suggestions.append("A more tailored or fitted silhouette would be more appropriate.")
        
        if occasion == "party":
            if color in ["dark", "neutral"] and contrast == "low":
                suggestions.append("Consider adding a colorful accessory or try a brighter color palette.")
            if texture == "light":
                suggestions.append("A heavier texture or bolder pattern could add excitement to a party outfit.")
                
        if occasion == "outdoor":
            if color == "dark":
                suggestions.append("Dark fabrics absorb heat; lighter colors are more comfortable for outdoor activities.")
            if texture == "heavy":
                suggestions.append("Heavy fabrics might be too warm or restrictive; try breathable, lighter materials.")

        return suggestions

    def _occasion_context(self, occasion):
        contexts = {
            "interview": "Interviews call for professional, conservative, and distraction-free attire.",
            "office": "Office wear should be neat, appropriate, and reflect workplace culture.",
            "party": "Parties welcome self-expression, fun colors, and bold styles.",
            "casual": "Casual occasions are relaxed - comfort and personal style come first.",
            "outdoor": "Outdoor wear should be comfortable, practical, and weather-appropriate."
        }
        return contexts.get(occasion, "This occasion requires appropriate attire.")

if __name__ == "__main__":
    from modules.rule_engine import RuleEngine
    re = RuleEngine()
    feats = {"color_dominance": "bright", "contrast_level": "high", "texture_density": "light", "silhouette_perception": "medium"}
    result = re.evaluate(feats, "interview")
    exp = Explainer()
    out = exp.explain(feats, result, "interview")
    print("Explainer output short:", out["short"])
    print("Explainer loaded.")
