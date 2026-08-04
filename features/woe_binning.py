"""
Weight of Evidence (WoE) Binning — Enterprise Edition
======================================================
WoE = ln(Dist Events / Dist Non-Events)  |  IV = Σ(%E - %NE) * WoE

Improvements:
  - Fine Classing → Chi-square merge → Coarse Classing (CHAID-style)
  - Monotonicity enforcement via greedy min-IV-loss adjacent merging
  - Missing value as explicit separate bin
  - Minimum bin size enforcement (min_bin_size % of population)
  - Rare category pooling for categoricals
  - Characteristic Stability Index (CSI) per feature
  - Full bin stats: event_rate, lift, ks_contribution
  - Production save/load via joblib
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
import warnings
import joblib
from pathlib import Path

warnings.filterwarnings("ignore")


def _safe_log(a, b):
    eps = 1e-8
    return float(np.log(max(a, eps) / max(b, eps)))


def _compute_bin_stats(counts, events, total_events, total_nonevents):
    counts    = np.asarray(counts,    dtype=np.int64)
    events    = np.asarray(events,    dtype=np.int64)
    nonevents = counts - events

    pct_e  = np.maximum(events    / max(total_events,     1), 1e-8)
    pct_ne = np.maximum(nonevents / max(total_nonevents,  1), 1e-8)
    woe    = np.log(pct_e / pct_ne)
    iv     = (pct_e - pct_ne) * woe
    er     = events / np.maximum(counts, 1)
    avg_er = total_events / max(total_events + total_nonevents, 1)
    lift   = er / max(avg_er, 1e-8)
    cum_e  = np.cumsum(pct_e / pct_e.sum())
    cum_ne = np.cumsum(pct_ne / pct_ne.sum())
    ks_c   = np.abs(cum_e - cum_ne)

    return pd.DataFrame({
        "count":           counts,
        "events":          events,
        "nonevents":       nonevents,
        "event_rate":      np.round(er,    6),
        "pct_events":      np.round(pct_e, 6),
        "pct_nonevents":   np.round(pct_ne, 6),
        "woe":             np.round(woe,   6),
        "iv":              np.round(iv,    6),
        "lift":            np.round(lift,  4),
        "ks_contribution": np.round(ks_c,  4),
    })


def _is_monotone(arr):
    d = np.diff(arr)
    return bool(np.all(d >= 0) or np.all(d <= 0))


def _enforce_monotone(edges, counts, events, total_e, total_ne, max_iter=60):
    for _ in range(max_iter):
        stats = _compute_bin_stats(counts, events, total_e, total_ne)
        woe   = stats["woe"].values
        if _is_monotone(woe) or len(counts) <= 2:
            break
        # Greedy: merge pair with minimum IV loss
        best_i, best_loss = -1, np.inf
        for i in range(len(counts) - 1):
            mc  = counts[i] + counts[i+1]
            me  = events[i] + events[i+1]
            mne = mc - me
            pe  = max(me  / max(total_e,  1), 1e-8)
            pne = max(mne / max(total_ne, 1), 1e-8)
            m_woe = np.log(pe / pne)
            m_iv  = (pe - pne) * m_woe
            loss  = abs(stats["iv"].values[i] + stats["iv"].values[i+1] - m_iv)
            if loss < best_loss:
                best_loss, best_i = loss, i
        if best_i < 0:
            break
        counts = np.concatenate([counts[:best_i], [counts[best_i]+counts[best_i+1]], counts[best_i+2:]])
        events = np.concatenate([events[:best_i], [events[best_i]+events[best_i+1]], events[best_i+2:]])
        edges  = np.delete(edges, best_i + 1)
    return edges, counts, events


def _chi2_merge(edges, counts, events, min_bins=3, p_thresh=0.05):
    try:
        from scipy.stats import chi2_contingency
    except ImportError:
        return edges, counts, events

    while len(counts) > min_bins:
        best_i, max_p = -1, -1.0
        for i in range(len(counts) - 1):
            ct = np.array([[events[i], counts[i]-events[i]],
                           [events[i+1], counts[i+1]-events[i+1]]])
            if ct.min() < 1:
                p = 1.0
            else:
                try:
                    _, p, _, _ = chi2_contingency(ct)
                except Exception:
                    p = 1.0
            if p > max_p:
                max_p, best_i = p, i
        if max_p < p_thresh:
            break
        i = best_i
        counts = np.concatenate([counts[:i], [counts[i]+counts[i+1]], counts[i+2:]])
        events = np.concatenate([events[:i], [events[i]+events[i+1]], events[i+2:]])
        edges  = np.delete(edges, i + 1)
    return edges, counts, events


class WoEBinner:
    """
    Enterprise WoE binner with chi-square merge + monotonicity enforcement.
    Handles continuous & categorical features; missing values as separate bin.
    """

    def __init__(
        self,
        n_fine_bins: int       = 20,
        n_bins: int            = 10,
        min_bin_size: float    = 0.03,
        force_monotone: bool   = True,
        use_chi2_merge: bool   = True,
        min_chi2_bins: int     = 3,
        chi2_p_threshold: float = 0.05,
    ):
        self.n_fine_bins      = n_fine_bins
        self.n_bins           = n_bins
        self.min_bin_size     = min_bin_size
        self.force_monotone   = force_monotone
        self.use_chi2_merge   = use_chi2_merge
        self.min_chi2_bins    = min_chi2_bins
        self.chi2_p_threshold = chi2_p_threshold

        self.bins_:        Dict[str, pd.DataFrame] = {}
        self.bin_edges_:   Dict[str, np.ndarray]   = {}
        self.iv_:          Dict[str, float]         = {}
        self.feature_type_: Dict[str, str]          = {}
        self.rare_cats_:   Dict[str, List]          = {}
        self._is_fitted = False

    # ── Continuous ──────────────────────────────────────────────────────────

    def fit_continuous(self, series: pd.Series, target: pd.Series, feature: str) -> "WoEBinner":
        miss   = series.isna()
        valid  = series[~miss].values
        vtgt   = target[~miss].values
        total_e  = int(target.sum())
        total_ne = len(target) - total_e
        total_n  = len(valid)

        # Fine classing
        try:
            _, edges = pd.qcut(valid, q=self.n_fine_bins, retbins=True, duplicates="drop")
            edges[0]  = -np.inf
            edges[-1] = np.inf
        except Exception:
            edges = np.array([-np.inf, np.inf])

        bidx   = np.digitize(valid, edges[1:-1])
        n_fine = len(edges) - 1
        fc = np.zeros(n_fine, dtype=np.int64)
        fe = np.zeros(n_fine, dtype=np.int64)
        for i in range(n_fine):
            m = bidx == i
            fc[i] = m.sum()
            fe[i] = int(vtgt[m].sum())

        nonempty = fc > 0
        fc, fe   = fc[nonempty], fe[nonempty]
        idx      = np.where(nonempty)[0]
        edges    = np.concatenate([[edges[idx[0]]], edges[idx + 1]])

        # Chi-square merge
        if self.use_chi2_merge and len(fc) > self.min_chi2_bins:
            edges, fc, fe = _chi2_merge(edges, fc, fe, self.min_chi2_bins, self.chi2_p_threshold)

        # Monotonicity
        if self.force_monotone:
            edges, fc, fe = _enforce_monotone(edges, fc, fe, total_e, total_ne)

        # Min bin size
        min_cnt = max(int(self.min_bin_size * total_n), 5)
        while len(fc) > 2:
            small = np.where(fc < min_cnt)[0]
            if len(small) == 0:
                break
            i = small[0]
            mi = 0 if i == 0 else (i - 1 if i == len(fc)-1 else (i-1 if fc[i-1] < fc[i+1] else i))
            fc    = np.concatenate([fc[:mi], [fc[mi]+fc[mi+1]],    fc[mi+2:]])
            fe    = np.concatenate([fe[:mi], [fe[mi]+fe[mi+1]],    fe[mi+2:]])
            edges = np.delete(edges, mi + 1)

        stats = _compute_bin_stats(fc, fe, total_e, total_ne)
        stats.insert(0, "bin_idx", range(len(stats)))
        stats["bin_lower"] = edges[:-1]
        stats["bin_upper"] = edges[1:]
        stats["bin_label"] = [
            (f"≤ {hi:.4f}" if np.isinf(lo) else f"> {lo:.4f}" if np.isinf(hi) else f"({lo:.4f}, {hi:.4f}]")
            for lo, hi in zip(edges[:-1], edges[1:])
        ]

        # Missing bin
        if miss.sum() > 0:
            mt = target[miss].values
            me = int(mt.sum())
            mc = len(mt)
            mne = mc - me
            pe  = max(me  / max(total_e,  1), 1e-8)
            pne = max(mne / max(total_ne, 1), 1e-8)
            mw  = np.log(pe / pne)
            mv  = (pe - pne) * mw
            avg_er = total_e / max(total_e + total_ne, 1)
            miss_row = pd.DataFrame([{
                "bin_idx": -1, "count": mc, "events": me, "nonevents": mne,
                "event_rate": round(me/max(mc,1), 6),
                "pct_events": round(pe, 6), "pct_nonevents": round(pne, 6),
                "woe": round(mw, 6), "iv": round(mv, 6),
                "lift": round((me/max(mc,1)) / max(avg_er, 1e-8), 4),
                "ks_contribution": 0.0,
                "bin_lower": np.nan, "bin_upper": np.nan, "bin_label": "MISSING",
            }])
            stats = pd.concat([miss_row, stats], ignore_index=True)

        self.bins_[feature]         = stats
        self.bin_edges_[feature]    = edges
        self.iv_[feature]           = float(stats["iv"].sum())
        self.feature_type_[feature] = "continuous"
        return self

    # ── Categorical ─────────────────────────────────────────────────────────

    def fit_categorical(self, series: pd.Series, target: pd.Series, feature: str) -> "WoEBinner":
        total_e  = int(target.sum())
        total_ne = len(target) - total_e
        total_n  = len(target)

        df = pd.DataFrame({"cat": series.astype(str), "tgt": target.values})
        cst = df.groupby("cat", observed=True).agg(cnt=("tgt","count"), evt=("tgt","sum")).reset_index()
        cst["pct"] = cst["cnt"] / total_n

        rare_cats = cst.loc[cst["pct"] < self.min_bin_size, "cat"].tolist()
        self.rare_cats_[feature] = rare_cats
        df["cat_m"] = df["cat"].apply(lambda c: "__RARE__" if c in rare_cats else c)

        rows = []
        avg_er = total_e / max(total_n, 1)
        for cat, grp in df.groupby("cat_m", observed=True):
            ne_ = int(grp["tgt"].sum())
            nc_ = len(grp)
            nn_ = nc_ - ne_
            pe  = max(ne_ / max(total_e,  1), 1e-8)
            pne = max(nn_ / max(total_ne, 1), 1e-8)
            wv  = np.log(pe / pne)
            iv  = (pe - pne) * wv
            rows.append({
                "bin_label": str(cat), "count": nc_, "events": ne_, "nonevents": nn_,
                "event_rate": round(ne_/max(nc_,1), 6),
                "pct_events": round(pe, 6), "pct_nonevents": round(pne, 6),
                "woe": round(wv, 6), "iv": round(iv, 6),
                "lift": round((ne_/max(nc_,1)) / max(avg_er,1e-8), 4),
                "ks_contribution": 0.0,
            })

        stats = pd.DataFrame(rows).sort_values("woe", ascending=False).reset_index(drop=True)
        stats.insert(0, "bin_idx", range(len(stats)))
        self.bins_[feature]         = stats
        self.iv_[feature]           = float(stats["iv"].sum())
        self.feature_type_[feature] = "categorical"
        return self

    def fit(self, X: pd.DataFrame, y: pd.Series, categorical_features=None) -> "WoEBinner":
        cat_feats = set(categorical_features or [])
        for col in X.columns:
            is_cat = (col in cat_feats or 
                      X[col].dtype == object or
                      'string' in str(X[col].dtype).lower() or
                      str(X[col].dtype) in ('StringDtype','category'))
            if is_cat:
                self.fit_categorical(X[col], y, col)
            else:
                self.fit_continuous(X[col], y, col)
        self._is_fitted = True
        return self

    # ── Transform ───────────────────────────────────────────────────────────

    def transform_feature(self, series: pd.Series, feature: str) -> pd.Series:
        assert feature in self.bins_, f"Feature '{feature}' not fitted."
        stats     = self.bins_[feature]
        feat_type = self.feature_type_[feature]
        result    = pd.Series(np.nan, index=series.index, dtype=float)

        if feat_type == "continuous":
            edges = self.bin_edges_.get(feature)
            if edges is None:
                return result.fillna(0.0)
            miss = series.isna()
            valid_idx = series.index[~miss]
            valid_vals = series[~miss].values
            bidx = np.digitize(valid_vals, edges[1:-1])

            valid_bins = stats[stats["bin_idx"] >= 0].reset_index(drop=True)
            for _, row in valid_bins.iterrows():
                mask_bool = bidx == int(row["bin_idx"])
                result.loc[valid_idx[mask_bool]] = row["woe"]

            if miss.sum() > 0:
                miss_rows = stats[stats["bin_idx"] == -1]
                mw = float(miss_rows["woe"].iloc[0]) if len(miss_rows) > 0 else 0.0
                result.loc[series.index[miss]] = mw

        else:
            rare_cats = self.rare_cats_.get(feature, [])
            rare_row  = stats[stats["bin_label"] == "__RARE__"]
            rare_woe  = float(rare_row["woe"].iloc[0]) if len(rare_row) > 0 else 0.0
            s_str = series.astype(str)
            for _, row in stats.iterrows():
                if row["bin_label"] == "__RARE__":
                    continue
                result.loc[s_str[s_str == str(row["bin_label"])].index] = row["woe"]
            result = result.fillna(rare_woe)

        return result.fillna(0.0)

    def transform(self, X: pd.DataFrame, features=None) -> pd.DataFrame:
        features = features or [f for f in X.columns if f in self.bins_]
        out = pd.DataFrame(index=X.index)
        for f in features:
            out[f + "_woe"] = self.transform_feature(X[f], f)
        return out

    # ── IV Summary ──────────────────────────────────────────────────────────

    def get_iv_summary(self, min_iv=0.0) -> pd.DataFrame:
        def _lbl(iv):
            if iv < 0.02: return "Unpredictive"
            if iv < 0.10: return "Weak"
            if iv < 0.30: return "Medium"
            if iv < 0.50: return "Strong"
            return "Suspicious"
        rows = [{"feature": f, "iv": round(v, 6), "strength": _lbl(v),
                 "type": self.feature_type_.get(f,"?"),
                 "n_bins": len(self.bins_[f][self.bins_[f]["bin_idx"] >= 0]) if f in self.bins_ else 0}
                for f, v in self.iv_.items() if v >= min_iv]
        return pd.DataFrame(rows).sort_values("iv", ascending=False).reset_index(drop=True)

    # ── CSI ─────────────────────────────────────────────────────────────────

    def compute_csi(self, expected: pd.Series, actual: pd.Series, feature: str) -> Dict:
        """Characteristic Stability Index. < 0.1 stable, 0.1-0.25 minor, > 0.25 major."""
        def _dist(s):
            woe_s = self.transform_feature(s, feature)
            stats = self.bins_[feature]
            out = {}
            for _, row in stats.iterrows():
                out[row["bin_label"]] = (woe_s == row["woe"]).sum() / max(len(s), 1)
            return out
        ed = _dist(expected)
        ad = _dist(actual)
        bins = set(ed) | set(ad)
        csi, rows = 0.0, []
        for b in bins:
            pe = max(ed.get(b, 0), 1e-8)
            pa = max(ad.get(b, 0), 1e-8)
            c  = (pa - pe) * np.log(pa / pe)
            csi += c
            rows.append({"bin": b, "pct_expected": pe, "pct_actual": pa, "csi": c})
        status = "STABLE" if csi < 0.1 else "MINOR SHIFT" if csi < 0.25 else "MAJOR SHIFT"
        return {"feature": feature, "csi": round(float(csi), 6), "status": status,
                "details": pd.DataFrame(rows).sort_values("csi", ascending=False)}

    # ── Serialization ────────────────────────────────────────────────────────

    def save(self, path: str):
        Path(path).mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "bins": self.bins_, "bin_edges": self.bin_edges_,
            "iv": self.iv_, "feature_type": self.feature_type_,
            "rare_cats": self.rare_cats_,
            "params": {
                "n_fine_bins": self.n_fine_bins, "n_bins": self.n_bins,
                "min_bin_size": self.min_bin_size, "force_monotone": self.force_monotone,
                "use_chi2_merge": self.use_chi2_merge, "min_chi2_bins": self.min_chi2_bins,
                "chi2_p_threshold": self.chi2_p_threshold,
            },
        }, f"{path}/woe_binner.pkl")

    @classmethod
    def load(cls, path: str) -> "WoEBinner":
        d = joblib.load(f"{path}/woe_binner.pkl")
        obj = cls(**d["params"])
        obj.bins_         = d["bins"]
        obj.bin_edges_    = d["bin_edges"]
        obj.iv_           = d["iv"]
        obj.feature_type_ = d["feature_type"]
        obj.rare_cats_    = d["rare_cats"]
        obj._is_fitted    = True
        return obj
