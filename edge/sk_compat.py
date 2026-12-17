"""Classes the frozen V13 pickles refer to (they were pickled from __main__ in the V13 notebook).
Importing this module and copying the names into __main__ lets joblib.load() find them.
Needs scikit-learn 1.6.1 (the exact version used to pickle the models)."""
import warnings
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class FiniteValueEncoder(BaseEstimator, TransformerMixin):
    """V13 TRAIN-fitted median imputation plus one invalid-value flag per input feature."""
    def fit(self, X, y=None):
        arr = np.asarray(X, dtype=np.float32).copy()
        arr[~np.isfinite(arr)] = np.nan
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            medians = np.nanmedian(arr, axis=0)
        medians = np.asarray(medians, dtype=np.float32)
        medians[~np.isfinite(medians)] = 0.0
        self.medians_ = medians
        self.n_features_in_ = arr.shape[1]
        return self

    def transform(self, X):
        arr = np.asarray(X, dtype=np.float32).copy()
        if arr.ndim != 2 or arr.shape[1] != self.n_features_in_:
            raise ValueError('Input feature width differs from fitted V13 schema.')
        invalid = ~np.isfinite(arr)
        arr[invalid] = np.nan
        missing = ~np.isfinite(arr)
        arr = np.where(missing, self.medians_[None, :], arr)
        return np.hstack([arr, missing.astype(np.float32)]).astype(np.float32, copy=False)


def signed_log1p(values):
    arr = np.asarray(values, dtype=np.float32)
    return (np.sign(arr) * np.log1p(np.abs(arr))).astype(np.float32, copy=False)


def register_in_main():
    import __main__
    __main__.FiniteValueEncoder = FiniteValueEncoder
    __main__.signed_log1p = signed_log1p
