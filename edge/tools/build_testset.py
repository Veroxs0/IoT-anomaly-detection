"""DEVELOPER TOOL (already run; its output is shipped in data/edge_testset/). Re-run only if you change the model set.
Builds the shared stream the laptop simulator and the ESP32 both replay, plus sklearn reference scores to check against.
Needs scikit-learn==1.6.1, the V13 outputs folder (joblib models) and the cache parquet files.
usage: python tools/build_testset.py V13_DIR CACHE_DIR OUT_DIR C_EXPORT_DIR"""
import sys, json, re, hashlib
from pathlib import Path
import numpy as np, pandas as pd, joblib
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sk_compat; sk_compat.register_in_main()
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import VarianceThreshold
from sklearn.ensemble import HistGradientBoostingClassifier

V13, CACHE, OUT, CEXP = map(Path, sys.argv[1:5]); OUT.mkdir(parents=True, exist_ok=True)
SEED, N_ROWS, NAN_FRAC = 42, 3000, 0.05
meta = json.loads((V13 / 'project_metadata.json').read_text()); feats = list(meta['feature_columns']); noiat = [c for c in feats if c != 'IAT']
thr = json.loads((V13 / 'selected_thresholds.json').read_text())
val = pd.read_parquet(CACHE / 'validation_primary.parquet'); train = pd.read_parquet(CACHE / 'train_balanced.parquet')
idx = np.random.default_rng(SEED + 5).choice(len(val), N_ROWS, replace=False)       # same recipe as Test D
sub = val.iloc[idx].reset_index(drop=True)
X46 = sub[feats].to_numpy(np.float32); Xno = sub[noiat].to_numpy(np.float32)
mask = np.random.default_rng(SEED + 6).random(X46.shape) < NAN_FRAC                 # same recipe as Test D parity run
X46n = X46.copy(); X46n[mask] = np.nan
X46.tofile(OUT / 'rows_all46.bin'); Xno.tofile(OUT / 'rows_noIAT.bin'); X46n.tofile(OUT / 'rows_all46_nan5pct.bin')
sub[['raw_label', 'attack_family', 'is_attack']].to_csv(OUT / 'rows_meta.csv', index_label='row')
pd.Series(feats, name='feature').to_csv(OUT / 'feature_order_all46.csv', index=False)

ref = pd.DataFrame({'row': np.arange(N_ROWS)}); info = {'thresholds_probability_or_score': {}, 'c_models': {}}
# --- the three C-exported HGB models: refit exactly as Test D did, then check the alert threshold matches the one baked into the C file
def pipe(clf): return Pipeline([('finite', sk_compat.FiniteValueEncoder()), ('variance', VarianceThreshold(0.0)), ('clf', clf)])
def hgb(it, leaves, lr): return pipe(HistGradientBoostingClassifier(learning_rate=lr, max_iter=it, max_leaf_nodes=leaves, class_weight='balanced', early_stopping=False, random_state=SEED))
frozen_hgb = joblib.load(V13 / 'histgradientboosting.joblib')['model']
small50 = hgb(50, 31, 0.1).fit(train[noiat], train['is_attack']); tiny25 = hgb(25, 15, 0.2).fit(train[feats], train['is_attack'])
for name, pl, Xc, Xn in (('hgb_selected_200x63_all46', frozen_hgb, X46, X46n), ('hgb_small_50x31_noIAT', small50, Xno, None), ('hgb_tiny_25x15_all46', tiny25, X46, X46n)):
    src = (CEXP / f'ids_{name}.c').read_text()
    logit = float(re.search(r'#define ALERT_LOGIT ([^f]+)f', src).group(1)); n_in = int(re.search(r'#define N_IN (\d+)', src).group(1))
    raw = pl.decision_function(Xc).astype(np.float64); ref[f'ref_raw_{name}'] = raw
    if Xn is not None: ref[f'ref_raw_{name}_nan5pct'] = pl.decision_function(Xn)
    # does the refit reproduce the C file's baked-in threshold? (compare against the probability threshold in the C comment)
    pthr = float(re.search(r'probability threshold ([0-9.]+)', src).group(1))
    info['c_models'][name] = {'alert_logit': logit, 'probability_threshold': pthr, 'n_in': n_in, 'rows_file': 'rows_noIAT.bin' if n_in == 45 else 'rows_all46.bin',
                              'ref_alert_rate': float((raw >= logit).mean()), 'c_source_sha256': hashlib.sha256(src.encode()).hexdigest()[:16]}
    print(name, 'n_in', n_in, 'alert logit', round(logit, 5), 'alert rate', round(float((raw >= logit).mean()), 4))
# --- the five frozen V13 models (scores via the same recipe as Test D)
sys.path.insert(0, str(Path(__file__).resolve().parent)); 
def score(b, X):
    k = b['kind']
    if k == 'probability': return b['model'].predict_proba(X)[:, 1]
    if k == 'anomaly': return -b['model'].decision_function(X)
    Z = b['preprocessor'].transform(X); rec = b['model'].named_steps['clf'].predict(Z); return np.mean((Z - rec) ** 2, axis=1)
FILES = {'Logistic Regression': 'logistic_regression', 'Random Forest': 'random_forest', 'HistGradientBoosting': 'histgradientboosting', 'Isolation Forest': 'isolation_forest', 'MLP Autoencoder': 'mlp_autoencoder'}
Xdf = sub[feats]
for n, f in FILES.items():
    b = joblib.load(V13 / f'{f}.joblib'); ref['ref_score_' + n.replace(' ', '_')] = score(b, Xdf).astype(np.float64); info['thresholds_probability_or_score'][n] = thr[n]
ref.to_csv(OUT / 'ref_scores.csv', index=False)
info.update({'n_rows': N_ROWS, 'seed': SEED, 'nan_fraction_in_nan_file': NAN_FRAC, 'source': 'validation_primary.parquet (V13 PRIMARY validation, never the sealed reserve)',
             'sklearn': __import__('sklearn').__version__, 'row_counts_by_family': sub['attack_family'].value_counts().to_dict(), 'feature_order_all46': feats})
(OUT / 'testset_info.json').write_text(json.dumps(info, indent=2))
print('written to', OUT, sorted(p.name for p in OUT.iterdir()))
