import sys
from pathlib import Path
import json

# Ensure project root is in path
BASE = Path(__file__).parent
sys.path.append(str(BASE))

def test_week_3():
    print("\n" + "="*50)
    print("   WEEK 3: SYSTEM VALIDATION TEST")
    print("="*50 + "\n")

    results = []

    # 1. BodySegmentor Load Test
    print("[Test 1] Loading BodySegmentor...")
    try:
        from perception_modules.body_segmentor import BodySegmentor
        segmentor = BodySegmentor()
        results.append(("BodySegmentor Load", "PASS"))
    except Exception as e:
        results.append(("BodySegmentor Load", f"FAIL: {e}"))

    # 2. BodySegmentor Execution Test
    print("[Test 2] Running Segmentation on person_001.jpg...")
    person = BASE / "data" / "person" / "person_001.jpg"
    try:
        if person.exists():
            seg_res = segmentor.segment(person)
            if "upper_mask" in seg_res:
                results.append(("Segmentation Run", "PASS"))
            else:
                results.append(("Segmentation Run", "FAIL: Invalid output"))
        else:
            results.append(("Segmentation Run", "SKIP: No person image"))
    except Exception as e:
        results.append(("Segmentation Run", f"FAIL: {e}"))

    # 3. ClothWarper Load Test
    print("[Test 3] Loading ClothWarper...")
    try:
        from perception_modules.cloth_warper import ClothWarper
        warper = ClothWarper()
        results.append(("ClothWarper Load", "PASS"))
    except Exception as e:
        results.append(("ClothWarper Load", f"FAIL: {e}"))

    # 4. ClothCompositor Load Test
    print("[Test 4] Loading ClothCompositor...")
    try:
        from perception_modules.cloth_compositor import ClothCompositor
        compositor = ClothCompositor()
        results.append(("ClothCompositor Load", "PASS"))
    except Exception as e:
        results.append(("ClothCompositor Load", f"FAIL: {e}"))

    # 5. Pipeline V2 Integration Test
    print("[Test 5] Loading Pipeline V2...")
    try:
        from perception_modules.tryon_pipeline_v2 import TryOnPipelineV2
        # Use simple analysis mode for test
        pipeline = TryOnPipelineV2(mode="analysis")
        results.append(("Pipeline V2 Load", "PASS"))
    except Exception as e:
        results.append(("Pipeline V2 Load", f"FAIL: {e}"))

    # 6. QualityChecker Load Test
    print("[Test 6] Loading QualityChecker...")
    try:
        from perception_modules.quality_checker import QualityChecker
        checker = QualityChecker()
        results.append(("QualityChecker Load", "PASS"))
    except Exception as e:
        results.append(("QualityChecker Load", f"FAIL: {e}"))

    # 7. Full Integration Run
    print("[Test 7] Full Pipeline Execution (Geometry Only)...")
    cloth = BASE / "data" / "cloth" / "cloth_001.jpg"
    out = BASE / "data" / "output" / "week3_test"
    try:
        if person.exists() and cloth.exists():
            rep = pipeline.run(person, cloth, out)
            if rep["success"]:
                results.append(("Full Pipeline Run", "PASS"))
                
                # Test Quality Checker on the result
                print("[Test 8] Scoring Result...")
                final_img = out / f"person_001_cloth_001_final.jpg"
                scores = checker.evaluate(final_img, person, cloth)
                print(f"Quality Score: {scores['total_score']} ({scores['grade']})")
                results.append(("Quality Scoring", "PASS"))
            else:
                results.append(("Full Pipeline Run", f"FAIL: {rep.get('error')}"))
                results.append(("Quality Scoring", "SKIP"))
        else:
            results.append(("Full Pipeline Run", "SKIP: Data missing"))
            results.append(("Quality Scoring", "SKIP"))
    except Exception as e:
        results.append(("Full Pipeline Run", f"FAIL: {e}"))
        results.append(("Quality Scoring", "SKIP"))

    # Summary
    print("\n" + "-"*30)
    print("   FINAL TEST SUMMARY")
    print("-"*30)
    passed = 0
    for test, status in results:
        print(f"{test:<25} : {status}")
        if status == "PASS":
            passed += 1
    
    print(f"\nScore: {passed}/{len(results)} tests passed.")

if __name__ == "__main__":
    test_week_3()
