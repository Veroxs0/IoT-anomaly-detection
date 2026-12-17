"""Build the CSV files the dashboard reads (results/dashboard/).

What it does
------------
Scores the 26,482-row PRIMARY validation sample (data/cache/validation_primary.parquet) once with the frozen
V13 HistGradientBoosting model (models/v13/histgradientboosting.joblib) and writes plain CSV/JSON files:

  threshold_sweep.csv   one row per threshold: total alerts, alerts per attack family, false alerts (benign flagged)
  family_totals.csv     number of flows per family in the sample
  top_alerts.csv        the 120 highest-scoring flows plus the 50 highest-scoring benign flows (170 rows)
  dashboard_meta.json   model, frozen threshold, sample size, confusion matrix at the selected threshold
  test_manifest.json    pass/fail checks (open this first; overall_pass must be true)

Rules kept: only validation_primary.parquet is read (the sealed reserve is never touched); the threshold is the
frozen TEST-calibrated one from models/v13/selected_thresholds.json; nothing is tuned on VALIDATION.

Run (from the project root, venv Python, scikit-learn 1.6.1):
    python dashboard/build_dashboard_data.py
Needs: pandas, pyarrow, numpy, joblib, scikit-learn==1.6.1.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "edge"))          # sk_compat: classes the V13 pickles need

FAMILIES = ["DDoS", "DoS", "Mirai", "Recon", "Spoofing", "Web-based", "BruteForce"]   # attack families, page order
EXPECTED_TOTALS = {"DDoS": 7233, "DoS": 2700, "Mirai": 2025, "Recon": 2410, "Spoofing": 1350,
                   "Web-based": 252, "BruteForce": 122, "Benign": 10390}
# Figures the page shows (all already produced by Tests B, C, D and the per-IP run). group = where on the page.
# edge_sim_summary.png is chosen per edge run by the page itself, so it is not listed here.
FIGURES = [
    ("why", "tests/B_shap_robustness/figures/shap_global_bar_raw_features.png", "Which features drive the alerts", "Mean absolute SHAP value per feature for the selected HGB (Test B). IAT dominates; see the limits box."),
    ("why", "tests/B_shap_robustness/figures/shap_global_beeswarm.png", "SHAP beeswarm", "Each dot is a flow; position shows whether the feature pushed the score towards attack (right) or benign (left)."),
    ("why", "tests/B_shap_robustness/figures/shap_waterfall_FP_highest_score.png", "A false alert, explained", "The highest-scoring benign flow (a false alert): which feature values pushed it over the threshold."),
    ("why", "tests/B_shap_robustness/figures/shap_waterfall_FN_lowest_score.png", "A missed attack, explained", "The attack flow with the lowest score (a missed attack): why the model saw it as benign."),
    ("why", "tests/B_shap_robustness/figures/shap_waterfall_TP_near_threshold.png", "A borderline true alert", "An attack scored just above the threshold: the kind of alert that flips first if the threshold moves."),
    ("fail", "tests/B_shap_robustness/figures/robustness_curves.png", "Missing values and noise (5 seeds)", "Macro attack recall and benign false-positive rate at the frozen thresholds as cells are blanked or noise is added (Test B)."),
    ("fail", "tests/B_shap_robustness/figures/evasion_curves.png", "Evasion: an attacker hides the top features", "Macro attack recall as the 3, 5 or 10 most important features are moved towards the benign median (alpha = 1 is the benign median). White-box assumption: the attacker knows which features matter (Test B)."),
    ("fail", "tests/C_iat_lofo_seeds/c_ablation_noise_lofo.png", "Without IAT, and unseen attack families", "Left: recall with and without IAT. Middle: benign false-positive rate under 5% noise. Right: HGB detection of an attack family it never saw in training (Test C)."),
    ("size", "tests/D_edge/d_size_speed_accuracy.png", "Model size and speed against accuracy", "Smaller HGB and RF variants: recall against serialized size (left) and time per flow, one thread (right) (Test D). Speeds are from the machine that ran the test."),
]
EXPECTED_CONFUSION = {"TN": 10287, "FP": 103, "FN": 780, "TP": 15312}        # V13 / runbook section 5, item 7


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", default=str(ROOT / "data" / "cache" / "validation_primary.parquet"))
    ap.add_argument("--models", default=str(ROOT / "models" / "v13"))
    ap.add_argument("--out", default=str(ROOT / "results" / "dashboard"))
    args = ap.parse_args()
    t0 = time.time()

    import numpy as np
    import pandas as pd
    try:
        import pyarrow  # noqa: F401  (pandas needs it to read the .parquet files)
    except ImportError:
        raise SystemExit("pyarrow is missing. Run: python -m pip install pyarrow   (or: python -m pip install -r requirements.txt)")
    import joblib
    import sklearn
    import sk_compat

    sample_path, models_dir, out = Path(args.sample), Path(args.models), Path(args.out)
    if "sealed" in sample_path.name.lower():
        raise SystemExit("Refusing to read the sealed reserve.")
    out.mkdir(parents=True, exist_ok=True)
    checks: list[dict] = []

    def check(name, ok, detail="", severity="fail"):
        checks.append({"name": name, "passed": bool(ok), "severity": severity, "detail": str(detail)})
        print(("[PASS] " if ok else ("[WARN] " if severity == "warn" else "[FAIL] ")) + f"{name}  {detail}")

    check("scikit_learn_is_1.6.1", sklearn.__version__ == "1.6.1", sklearn.__version__)
    meta = json.loads((models_dir / "project_metadata.json").read_text(encoding="utf-8"))
    thresholds = json.loads((models_dir / "selected_thresholds.json").read_text(encoding="utf-8"))
    feats = meta["feature_columns"]
    thr = float(thresholds["HistGradientBoosting"])

    v = pd.read_parquet(sample_path)
    check("sample_row_count_26482", len(v) == 26482, f"{len(v)} rows from {sample_path.name}")
    check("sample_has_all_46_features_and_labels", all(c in v.columns for c in feats + ["attack_family", "raw_label", "is_attack"]),
          f"{len(feats)} feature columns")
    fam = v["attack_family"].astype(str).str.strip()
    fam = fam.where(~fam.str.lower().isin(["benign", "benigntraffic"]), "Benign")
    totals = fam.value_counts().to_dict()
    check("family_counts_match_v13", all(totals.get(k) == n for k, n in EXPECTED_TOTALS.items()), json.dumps(totals))

    sk_compat.register_in_main()
    spec = joblib.load(models_dir / "histgradientboosting.joblib")
    check("model_is_histgradientboosting", spec.get("algorithm") == "HistGradientBoosting" or spec.get("candidate_name"),
          f"{spec.get('algorithm')} / {spec.get('candidate_name')}")
    score = spec["model"].predict_proba(v[feats])[:, 1]
    check("scores_finite_and_in_0_1", bool(np.isfinite(score).all() and score.min() >= 0 and score.max() <= 1),
          f"min {score.min():.6f} max {score.max():.6f}")

    is_att = (fam != "Benign").to_numpy()
    alert = score >= thr
    cm = {"TN": int((~alert & ~is_att).sum()), "FP": int((alert & ~is_att).sum()),
          "FN": int((~alert & is_att).sum()), "TP": int((alert & is_att).sum())}
    check("confusion_matrix_reproduces_v13", cm == EXPECTED_CONFUSION, json.dumps(cm))

    # ---- threshold sweep (0.050 .. 0.995 step 0.005, plus the exact frozen threshold)
    grid = sorted(set(np.round(np.arange(0.05, 0.9951, 0.005), 3).tolist() + [thr]))
    fam_arr = fam.to_numpy()
    fam_masks = {f: fam_arr == f for f in FAMILIES}
    benign_mask = fam_arr == "Benign"
    rows = []
    for t in grid:
        a = score >= t
        rows.append([t, int(a.sum())] + [int((a & fam_masks[f]).sum()) for f in FAMILIES] + [int((a & benign_mask).sum()),
                     int(abs(t - thr) < 1e-12)])
    sweep = pd.DataFrame(rows, columns=["threshold", "total_alerts"] + [f"alerts_{f}" for f in FAMILIES]
                         + ["false_alerts_benign", "is_selected"])
    sweep.to_csv(out / "threshold_sweep.csv", index=False, float_format="%.16g")
    check("sweep_contains_selected_threshold", int(sweep["is_selected"].sum()) == 1, f"{len(sweep)} thresholds")
    sel = sweep[sweep["is_selected"] == 1].iloc[0]
    check("sweep_row_matches_confusion", int(sel["total_alerts"]) == cm["TP"] + cm["FP"] and int(sel["false_alerts_benign"]) == cm["FP"],
          f"alerts {int(sel['total_alerts'])}")

    pd.DataFrame({"family": FAMILIES + ["Benign"], "flows": [int(totals[f]) for f in FAMILIES] + [int(totals["Benign"])]}) \
        .to_csv(out / "family_totals.csv", index=False)

    # ---- top alerts: 120 highest-scoring flows + 50 highest-scoring benign flows (deduplicated)
    df = pd.DataFrame({"row_in_validation_primary": np.arange(len(v)), "score": score,
                       "fine_label": v["raw_label"].astype(str).to_numpy(), "family": fam_arr})
    top = pd.concat([df.sort_values("score", ascending=False, kind="stable").head(120),
                     df[df["family"] == "Benign"].sort_values("score", ascending=False, kind="stable").head(50)])
    top = top.drop_duplicates("row_in_validation_primary").sort_values("score", ascending=False, kind="stable")
    top.to_csv(out / "top_alerts.csv", index=False, float_format="%.6f")
    check("top_alerts_has_170_rows", len(top) == 170, f"{len(top)} rows")

    # ---- figure list for the page; every file must exist (the page only shows what is listed here)
    figs = pd.DataFrame(FIGURES, columns=["group", "path", "title", "caption"])
    results_dir = ROOT / "results"
    missing = [x for x in figs["path"] if not (results_dir / x).is_file()]
    figs.to_csv(out / "figures.csv", index=False)
    check("all_listed_figures_exist", not missing, f"{len(figs)} figures" if not missing else f"missing: {missing}")

    macro_recall = float(np.mean([(sel[f"alerts_{f}"] / totals[f]) for f in FAMILIES]))
    info = {
        "model": "HistGradientBoosting", "candidate": spec.get("candidate_name"),
        "threshold": thr, "threshold_source": "models/v13/selected_thresholds.json (calibrated on TEST at 1% benign false-alarm rate)",
        "sample": "data/cache/validation_primary.parquet (PRIMARY validation sample; the sealed reserve is not used)",
        "n_flows": int(len(v)), "n_benign": int(totals["Benign"]), "n_attack": int(len(v) - totals["Benign"]),
        "confusion_at_selected_threshold": cm, "alerts_at_selected_threshold": cm["TP"] + cm["FP"],
        "family_average_attack_recall_at_selected_threshold": round(macro_recall, 4),
        "flow_weighted_attack_recall_at_selected_threshold": round(cm["TP"] / (cm["TP"] + cm["FN"]), 4),
        "sklearn": sklearn.__version__, "generated_by": "dashboard/build_dashboard_data.py",
    }
    (out / "dashboard_meta.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

    n_fail = sum(1 for c in checks if not c["passed"] and c["severity"] == "fail")
    n_warn = sum(1 for c in checks if not c["passed"] and c["severity"] == "warn")
    manifest = {"test_id": "dashboard_data_build", "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "runtime_minutes": round((time.time() - t0) / 60, 2), "overall_pass": n_fail == 0,
                "n_checks": len(checks), "n_failed": n_fail, "n_warned": n_warn, "checks": checks, "info": info}
    (out / "test_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n==== {'ALL REQUIRED CHECKS PASSED' if n_fail == 0 else str(n_fail) + ' CHECK(S) FAILED'} | files in {out}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
