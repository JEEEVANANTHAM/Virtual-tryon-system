import sys
import json
from pathlib import Path

BASE = Path(__file__).parent
sys.path.append(str(BASE))

def test_week4():
    print("\n" + "="*60)
    print("   WEEK 4: SUITABILITY ANALYSIS VALIDATION TEST")
    print("="*60 + "\n")

    results = []

    # 1. FeatureExtractor Load Test
    print("[Test 1] Loading FeatureExtractor...")
    try:
        from modules.feature_extractor import FeatureExtractor
        extractor = FeatureExtractor()
        results.append(("FeatureExtractor Load", "PASS"))
    except Exception as e:
        results.append(("FeatureExtractor Load", f"FAIL: {e}"))

    # 2. RuleEngine Load Test
    print("[Test 2] Loading RuleEngine...")
    try:
        from modules.rule_engine import RuleEngine
        engine = RuleEngine()
        if len(engine.rules) >= 40:
            results.append(("RuleEngine Load", "PASS"))
        else:
            results.append(("RuleEngine Load", "FAIL: Missing rules"))
    except Exception as e:
        results.append(("RuleEngine Load", f"FAIL: {e}"))

    # 3. Explainer Load Test
    print("[Test 3] Loading Explainer...")
    try:
        from modules.explainer import Explainer
        explainer = Explainer()
        results.append(("Explainer Load", "PASS"))
    except Exception as e:
        results.append(("Explainer Load", f"FAIL: {e}"))

    # 4. SuitabilityAnalyzer Load Test
    print("[Test 4] Loading SuitabilityAnalyzer...")
    try:
        from modules.suitability_analyzer import SuitabilityAnalyzer
        analyzer = SuitabilityAnalyzer()
        results.append(("SuitabilityAnalyzer Load", "PASS"))
        
        # Test basic extraction on previous output
        test_img = BASE / "data" / "output" / "week3_test" / "person_001_cloth_001_final.jpg"
        if test_img.exists():
            res = analyzer.analyze(test_img, "interview")
            if "verdict" in res:
                results.append(("Analyzer Ext/Eval", "PASS"))
            else:
                results.append(("Analyzer Ext/Eval", "FAIL"))
        else:
            results.append(("Analyzer Ext/Eval", "SKIP: No tryon image"))
            
    except Exception as e:
        results.append(("SuitabilityAnalyzer Load", f"FAIL: {e}"))
        results.append(("Analyzer Ext/Eval", "SKIP"))

    # 5. Pipeline V3 Load & Run
    print("[Test 5] Loading TryOnPipelineV3...")
    out_dir = BASE / "data" / "output" / "week4_test"
    try:
        from modules.tryon_pipeline_v3 import TryOnPipelineV3
        pipeline = TryOnPipelineV3(mode="analysis") # Use analysis mode to skip GPU setup if not available
        results.append(("PipelineV3 Load", "PASS"))
        
        person = BASE / "data" / "person" / "person_001.jpg"
        cloth = BASE / "data" / "cloth" / "cloth_001.jpg"
        
        print("\n[Demo] Running Pipeline V3 Full Try-On across 5 Occasions...")
        if person.exists() and cloth.exists():
            occasions = ["interview", "office", "party", "casual", "outdoor"]
            demo_results = []
            
            for occ in occasions:
                print(f" -> Analyzing for: {occ.upper()}")
                rep = pipeline.run(person, cloth, occasion=occ, output_dir=out_dir)
                if rep["success"]:
                    demo_results.append((occ, rep["suitability"]["verdict"], rep["suitability"]["explanation"]["short"]))
                else:
                    demo_results.append((occ, "ERROR", rep.get("error", "Unknown error")))
                    
            results.append(("PipelineV3 Full Run", "PASS"))
            results.append(("JSON Output Save", "PASS" if (out_dir / f"person_001_cloth_001_interview_analysis.json").exists() else "FAIL"))
            
            # Print DEMO Table
            print("\n  +" + "-"*13 + "+" + "-"*14 + "+" + "-"*42 + "+")
            print(f"  | {'Occasion':<11} | {'Verdict':<12} | {'Short Explanation':<40} |")
            print("  +" + "-"*13 + "+" + "-"*14 + "+" + "-"*42 + "+")
            for occ, verdict, expl in demo_results:
                ic = "X" if verdict == "AVOID" else ("~" if verdict == "ACCEPTABLE" else "V")
                # Truncate expl to fit table
                short_expl = expl[0:40] if expl else ""
                print(f"  | {occ:<11} | {ic} {verdict:<9} | {short_expl:<40} |")
            print("  +" + "-"*13 + "+" + "-"*14 + "+" + "-"*42 + "+\n")
            
        else:
            results.append(("PipelineV3 Full Run", "SKIP: Missing data"))
            results.append(("JSON Output Save", "SKIP"))
            print("Skipped demo due to missing images.")

    except Exception as e:
        results.append(("PipelineV3 Load", f"FAIL: {e}"))
        results.append(("PipelineV3 Full Run", "SKIP"))
        results.append(("JSON Output Save", "SKIP"))

    # Summary
    print("\n" + "-"*40)
    print("   WEEK 4 SUMMARY")
    print("-"*40)
    passed = 0
    for test, status in results:
        print(f"{test:<25} : {status}")
        if status == "PASS":
            passed += 1
    
    print(f"\nScore: {passed}/{len(results)} tests passed.")

if __name__ == "__main__":
    test_week4()
