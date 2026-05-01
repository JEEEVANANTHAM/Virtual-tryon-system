import csv
from pathlib import Path
from sklearn.metrics import accuracy_score, classification_report, cohen_kappa_score, confusion_matrix

def load_annotations(csv_path):
    labels = []
    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                labels.append(row)
    except FileNotFoundError:
        print(f"Warning: {csv_path} not found.")
    return labels

def compute_all_metrics(labels):
    if not labels:
        return {}
        
    y_true = [row["human_verdict"] for row in labels]
    y_pred = [row["system_verdict"] for row in labels]
    occasions = [row["occasion"] for row in labels]
    
    metrics = {
        "overall_accuracy": accuracy_score(y_true, y_pred),
        "cohen_kappa": cohen_kappa_score(y_true, y_pred),
        "classification_report": classification_report(y_true, y_pred, output_dict=True, zero_division=0),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=["SUITABLE", "ACCEPTABLE", "AVOID"]),
        "class_labels": ["SUITABLE", "ACCEPTABLE", "AVOID"],
        "total_samples": len(y_true),
        "occasion_accuracy": {}
    }
    
    # Occasion breakdown
    occ_groups = {}
    for i in range(len(y_true)):
        occ = occasions[i]
        if occ not in occ_groups:
            occ_groups[occ] = {"t": [], "p": []}
        occ_groups[occ]["t"].append(y_true[i])
        occ_groups[occ]["p"].append(y_pred[i])
        
    for occ, data in occ_groups.items():
        metrics["occasion_accuracy"][occ] = {
            "accuracy": accuracy_score(data["t"], data["p"]),
            "support": len(data["t"])
        }
        
    # Feature Correlation
    metrics["feature_correlations"] = {
        "color_dominance": {},
        "contrast_level": {},
        "texture_density": {},
        "silhouette_perception": {}
    }
    
    for row in labels:
        v = row["system_verdict"]
        for feat in metrics["feature_correlations"].keys():
            val = row[feat]
            if val not in metrics["feature_correlations"][feat]:
                metrics["feature_correlations"][feat][val] = {"SUITABLE": 0, "ACCEPTABLE": 0, "AVOID": 0}
            metrics["feature_correlations"][feat][val][v] += 1
            
    return metrics

def print_report(metrics_dict):
    if not metrics_dict:
        print("No metrics to report. Check your annotations.csv file.")
        return
        
    print("\n" + "="*50)
    print(" SUITABILITY ANALYSIS EVALUATION REPORT ")
    print("="*50)
    
    print(f"\nTotal Annotations Reviewed: {metrics_dict['total_samples']}")
    print(f"Overall Accuracy: {metrics_dict['overall_accuracy']*100:.1f}%")
    kappa = metrics_dict['cohen_kappa']
    print(f"Cohen's Kappa Score: {kappa:.2f} ", end="")
    if kappa > 0.8: print("(Almost Perfect)")
    elif kappa > 0.6: print("(Substantial Agreement)")
    elif kappa > 0.4: print("(Moderate Agreement)")
    elif kappa > 0.2: print("(Fair Agreement)")
    else: print("(Slight Agreement)")
    
    print("\n--- PER-CLASS PERFORMANCE ---")
    crep = metrics_dict["classification_report"]
    print(f"{'Class':<12} {'Precision':<10} {'Recall':<10} {'F1-Score':<10} {'Support'}")
    for cls in metrics_dict["class_labels"]:
        if cls in crep:
            print(f"{cls:<12} {crep[cls]['precision']:.2f}{'':<6} {crep[cls]['recall']:.2f}{'':<6} {crep[cls]['f1-score']:.2f}{'':<6} {crep[cls]['support']}")
            
    print("\n--- CONFUSION MATRIX ---")
    print("                Predicted (Y)")
    print("              S    A    X")
    print("Actual (X)")
    cm = metrics_dict["confusion_matrix"]
    print(f"  SUITABLE    {cm[0][0]:<4} {cm[0][1]:<4} {cm[0][2]:<4}")
    print(f"  ACCEPTABLE  {cm[1][0]:<4} {cm[1][1]:<4} {cm[1][2]:<4}")
    print(f"  AVOID       {cm[2][0]:<4} {cm[2][1]:<4} {cm[2][2]:<4}")

    print("\n--- PER-OCCASION ACCURACY ---")
    for occ, stats in metrics_dict["occasion_accuracy"].items():
        print(f"{occ:<12} : {stats['accuracy']*100:5.1f}% (n={stats['support']})")

    print("\n--- FEATURE CORRELATIONS ---")
    for feat, vals in metrics_dict["feature_correlations"].items():
        print(f"Feature: {feat}")
        for val, counts in vals.items():
            tot = sum(counts.values())
            print(f"  {val:<10} -> S:{counts['SUITABLE']:<3} A:{counts['ACCEPTABLE']:<3} X:{counts['AVOID']:<3} (total: {tot})")
            
def save_report(metrics_dict, output_path):
    import sys
    original_stdout = sys.stdout
    with open(output_path, 'w', encoding="utf-8") as f:
        sys.stdout = f
        print_report(metrics_dict)
        sys.stdout = original_stdout
        
if __name__ == "__main__":
    csv_path = Path(__file__).parent.parent / "data" / "annotations.csv"
    labels = load_annotations(csv_path)
    if len(labels) < 10:
        print(f"Warning: Only {len(labels)} annotations found. Need more for meaningful metrics.")
    metrics = compute_all_metrics(labels)
    print_report(metrics)
    out_txt = Path(__file__).parent / "suitability_eval_report.txt"
    if metrics:
        save_report(metrics, out_txt)
        print(f"\nReport saved to: {out_txt}")
