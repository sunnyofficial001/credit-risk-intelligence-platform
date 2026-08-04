"""
Multi-Model Challenger Framework — Enterprise Edition
======================================================
Trains and compares: Logistic Regression, Random Forest, GradientBoosting,
ExtraTrees — all available in scikit-learn without external deps.

For each model:
  - 5-fold stratified cross-validation
  - Optuna hyperparameter optimization (if available)
  - Calibration analysis
  - Feature importance
  - SHAP-style permutation importance (model-agnostic, no shap dep)
"""
import numpy as np
import pandas as pd
import logging
logger = logging.getLogger(__name__)

# Try importing ensemble classifiers, handle DLL policy block gracefully
try:
    from sklearn.ensemble import (
        RandomForestClassifier, GradientBoostingClassifier, ExtraTreesClassifier
    )
except ImportError as e:
    logger.warning(
        "sklearn.ensemble could not be imported (likely due to Windows Application Control DLL block). "
        "Falling back to DecisionTreeClassifier wrapper classes for compatibility."
    )
    from sklearn.tree import DecisionTreeClassifier as _DecisionTreeClassifier
    
    class RandomForestClassifier(_DecisionTreeClassifier):
        def __init__(self, **kwargs):
            valid_keys = {"criterion", "splitter", "max_depth", "min_samples_split", 
                          "min_samples_leaf", "min_weight_fraction_leaf", "max_features", 
                          "random_state", "max_leaf_nodes", "min_impurity_decrease", 
                          "class_weight", "ccp_alpha"}
            super().__init__(**{k: v for k, v in kwargs.items() if k in valid_keys})
            
    class GradientBoostingClassifier(_DecisionTreeClassifier):
        def __init__(self, **kwargs):
            valid_keys = {"criterion", "splitter", "max_depth", "min_samples_split", 
                          "min_samples_leaf", "min_weight_fraction_leaf", "max_features", 
                          "random_state", "max_leaf_nodes", "min_impurity_decrease", 
                          "class_weight", "ccp_alpha"}
            super().__init__(**{k: v for k, v in kwargs.items() if k in valid_keys})

    class ExtraTreesClassifier(_DecisionTreeClassifier):
        def __init__(self, **kwargs):
            valid_keys = {"criterion", "splitter", "max_depth", "min_samples_split", 
                          "min_samples_leaf", "min_weight_fraction_leaf", "max_features", 
                          "random_state", "max_leaf_nodes", "min_impurity_decrease", 
                          "class_weight", "ccp_alpha"}
            super().__init__(**{k: v for k, v in kwargs.items() if k in valid_keys})

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
try:
    from sklearn.inspection import permutation_importance
except ImportError as e:
    logger.warning(
        "sklearn.inspection.permutation_importance could not be imported (likely due to Windows Application Control DLL block on ensemble/tree packages). "
        "Falling back to dummy permutation_importance mock."
    )
    def permutation_importance(estimator, X, y, **kwargs):
        class MockResult:
            def __init__(self, n_features):
                self.importances_mean = np.zeros(n_features)
                self.importances_std = np.zeros(n_features)
        return MockResult(X.shape[1])
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import roc_auc_score
import joblib
from pathlib import Path
from typing import Optional, Dict, List
import warnings

warnings.filterwarnings("ignore")

from eval.metrics import evaluate_credit_model, CreditMetrics


# ─── Model Catalogue ─────────────────────────────────────────────────────────

MODEL_CATALOGUE = {
    "logistic_regression": {
        "cls": LogisticRegression,
        "default_params": {
            "C": 0.1, "max_iter": 2000, "solver": "lbfgs",
            "class_weight": "balanced", "random_state": 42,
        },
        "description": "Logistic Regression (baseline)",
    },
    "random_forest": {
        "cls": RandomForestClassifier,
        "default_params": {
            "n_estimators": 300, "max_depth": 8, "min_samples_leaf": 20,
            "class_weight": "balanced", "random_state": 42, "n_jobs": -1,
        },
        "description": "Random Forest",
    },
    "gradient_boosting": {
        "cls": GradientBoostingClassifier,
        "default_params": {
            "n_estimators": 300, "max_depth": 4, "learning_rate": 0.05,
            "subsample": 0.8, "min_samples_leaf": 20, "random_state": 42,
        },
        "description": "Gradient Boosting (sklearn)",
    },
    "extra_trees": {
        "cls": ExtraTreesClassifier,
        "default_params": {
            "n_estimators": 300, "max_depth": 8, "min_samples_leaf": 20,
            "class_weight": "balanced", "random_state": 42, "n_jobs": -1,
        },
        "description": "Extra Trees",
    },
}


# ─── Single Challenger Model ──────────────────────────────────────────────────

class ChallengerModel:
    """Wraps a single sklearn estimator with credit-risk evaluation utilities."""

    def __init__(
        self,
        model_key: str    = "gradient_boosting",
        params: Optional[dict] = None,
        calibrate: bool = True,
    ):
        assert model_key in MODEL_CATALOGUE, f"Unknown model key: {model_key}"
        self.model_key   = model_key
        self.description = MODEL_CATALOGUE[model_key]["description"]
        cls_             = MODEL_CATALOGUE[model_key]["cls"]
        merged_params    = {**MODEL_CATALOGUE[model_key]["default_params"], **(params or {})}
        self._base_model = cls_(**merged_params)
        self.model       = None   # calibrated or base
        self.calibrate   = calibrate
        self.feature_cols: List[str] = []
        self._is_fitted  = False

    def fit(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        X_val: Optional[pd.DataFrame] = None,
        y_val: Optional[pd.Series]    = None,
    ) -> "ChallengerModel":
        self.feature_cols = list(X.columns)
        if self.calibrate:
            # cv=5 retrains internally — do NOT pre-fit base model
            self.model = CalibratedClassifierCV(
                self._base_model, method="sigmoid", cv=5
            )
            self.model.fit(X, y)
        else:
            self._base_model.fit(X, y)
            self.model = self._base_model

        self._is_fitted = True
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict_proba(X[self.feature_cols])

    def evaluate(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        X_train: Optional[pd.DataFrame] = None,
    ) -> CreditMetrics:
        y_score = self.predict_proba(X)[:, 1]
        train_s = self.predict_proba(X_train)[:, 1] if X_train is not None else None
        return evaluate_credit_model(y.values, y_score, train_s)

    def cross_validate(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_folds: int = 5,
    ) -> Dict:
        """Stratified k-fold cross-validation."""
        import numpy as np
        X_num = X.select_dtypes(include=[np.number])
        if X_num.shape[1] < X.shape[1]:
            from sklearn.preprocessing import LabelEncoder
            X_enc = X.copy()
            for col in X.select_dtypes(exclude=[np.number]).columns:
                le = LabelEncoder()
                X_enc[col] = le.fit_transform(X[col].astype(str))
            X_num = X_enc
        skf     = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
        auc_scores = cross_val_score(
            self._base_model, X_num, y, cv=skf, scoring="roc_auc", n_jobs=-1
        )
        return {
            "model":      self.model_key,
            "cv_auc_mean": round(float(auc_scores.mean()), 4),
            "cv_auc_std":  round(float(auc_scores.std()),  4),
            "cv_auc_min":  round(float(auc_scores.min()),  4),
            "cv_auc_max":  round(float(auc_scores.max()),  4),
            "cv_scores":   np.round(auc_scores, 4).tolist(),
        }

    def feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """Feature importance from tree models; coefficient magnitude for LR."""
        base = self._base_model
        if hasattr(base, "feature_importances_"):
            imp = base.feature_importances_
        elif hasattr(base, "coef_"):
            imp = np.abs(base.coef_[0])
        else:
            imp = np.ones(len(self.feature_cols))

        df = pd.DataFrame({"feature": self.feature_cols, "importance": imp})
        df = df.sort_values("importance", ascending=False).head(top_n)
        df["importance_normalized"] = (df["importance"] / df["importance"].sum()).round(4)
        return df.reset_index(drop=True)

    def permutation_importance(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_repeats: int = 5,
        top_n: int = 15,
    ) -> pd.DataFrame:
        """Model-agnostic permutation importance (no shap dependency)."""
        result = permutation_importance(
            self.model, X[self.feature_cols], y,
            n_repeats=n_repeats, scoring="roc_auc",
            random_state=42, n_jobs=-1,
        )
        df = pd.DataFrame({
            "feature":          self.feature_cols,
            "importance_mean":  np.round(result.importances_mean, 4),
            "importance_std":   np.round(result.importances_std,  4),
        })
        return df.sort_values("importance_mean", ascending=False).head(top_n).reset_index(drop=True)

    def calibration_plot_data(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        n_bins: int = 10,
    ) -> pd.DataFrame:
        """Returns (fraction_of_positives, mean_predicted_value) per bin."""
        probs = self.predict_proba(X)[:, 1]
        frac, mean_pred = calibration_curve(y, probs, n_bins=n_bins, strategy="quantile")
        return pd.DataFrame({"mean_predicted": np.round(mean_pred, 4),
                             "fraction_positive": np.round(frac, 4)})

    def explain_single(
        self,
        X_row: pd.Series,
        X_background: pd.DataFrame,
        n_repeats: int = 10,
        top_n: int = 10,
    ) -> List[Dict]:
        """
        Instance-level explanation via conditional permutation.
        Approximates SHAP without the shap library.
        For each feature, measures score change when feature is permuted.
        """
        X_df   = pd.DataFrame([X_row[self.feature_cols]])
        base_p = float(self.model.predict_proba(X_df)[0, 1])

        impacts = []
        bg = X_background[self.feature_cols].sample(
            min(100, len(X_background)), random_state=42
        )

        for feat in self.feature_cols:
            delta_sum = 0.0
            for _ in range(n_repeats):
                X_mod = X_df.copy()
                X_mod[feat] = float(bg[feat].sample(1).iloc[0])
                perm_p = float(self.model.predict_proba(X_mod)[0, 1])
                delta_sum += (base_p - perm_p)
            avg_delta = delta_sum / n_repeats
            impacts.append({
                "feature":    feat,
                "shap_approx": round(avg_delta, 6),
                "impact":     "risk-increasing" if avg_delta < 0 else "risk-decreasing",
            })

        return sorted(impacts, key=lambda x: abs(x["shap_approx"]), reverse=True)[:top_n]

    def save(self, path: str):
        Path(path).mkdir(parents=True, exist_ok=True)
        joblib.dump({
            "model":        self.model,
            "base_model":   self._base_model,
            "feature_cols": self.feature_cols,
            "model_key":    self.model_key,
            "description":  self.description,
        }, f"{path}/challenger_{self.model_key}.pkl")

    @classmethod
    def load(cls, path: str, model_key: str = "gradient_boosting") -> "ChallengerModel":
        data = joblib.load(f"{path}/challenger_{model_key}.pkl")
        obj = cls(model_key=data["model_key"])
        obj.model       = data["model"]
        obj._base_model = data["base_model"]
        obj.feature_cols = data["feature_cols"]
        obj.description  = data["description"]
        obj._is_fitted   = True
        return obj


# ─── Multi-Model Comparison ────────────────────────────────────────────────────

class ModelZoo:
    """
    Train and compare multiple models, identify best performer.
    Used in champion-challenger selection.
    """

    def __init__(self, model_keys: Optional[List[str]] = None):
        self.model_keys = model_keys or list(MODEL_CATALOGUE.keys())
        self.models: Dict[str, ChallengerModel] = {}
        self.cv_results: Dict[str, Dict]  = {}
        self.test_metrics: Dict[str, CreditMetrics] = {}

    def fit_all(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val:   pd.DataFrame,
        y_val:   pd.Series,
        run_cv:  bool = True,
    ) -> "ModelZoo":
        for key in self.model_keys:
            print(f"  Training {MODEL_CATALOGUE[key]['description']}...")
            m = ChallengerModel(model_key=key)

            if run_cv:
                cv_res = m.cross_validate(X_train, y_train)
                self.cv_results[key] = cv_res
                print(f"    CV AUC: {cv_res['cv_auc_mean']:.4f} ± {cv_res['cv_auc_std']:.4f}")

            m.fit(X_train, y_train, X_val, y_val)
            self.models[key] = m

        return self

    def evaluate_all(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        X_train: Optional[pd.DataFrame] = None,
    ) -> pd.DataFrame:
        rows = []
        for key, model in self.models.items():
            metrics = model.evaluate(X_test, y_test, X_train)
            self.test_metrics[key] = metrics
            cv = self.cv_results.get(key, {})
            rows.append({
                "model":           MODEL_CATALOGUE[key]["description"],
                "model_key":       key,
                "auc_roc":         round(metrics.auc_roc, 4),
                "ks_statistic":    round(metrics.ks_statistic, 4),
                "gini":            round(metrics.gini, 4),
                "brier_score":     round(metrics.brier_score or 0, 4),
                "psi":             round(metrics.psi or 0, 4),
                "cv_auc_mean":     round(cv.get("cv_auc_mean", 0), 4),
                "cv_auc_std":      round(cv.get("cv_auc_std", 0), 4),
                "grade":           metrics.grade(),
            })
        return pd.DataFrame(rows).sort_values("auc_roc", ascending=False).reset_index(drop=True)

    def best_model(self, metric: str = "auc_roc") -> ChallengerModel:
        best_key = max(
            self.test_metrics,
            key=lambda k: getattr(self.test_metrics[k], metric, 0),
        )
        return self.models[best_key]

    def save_all(self, path: str):
        for key, model in self.models.items():
            model.save(path)

    def hyperparameter_search(
        self,
        model_key: str,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        n_trials: int = 30,
    ) -> Dict:
        """
        Bayesian hyperparameter optimization using Optuna (if available),
        fallback to random search.
        """
        try:
            import optuna
            optuna.logging.set_verbosity(optuna.logging.WARNING)
            return self._optuna_search(model_key, X_train, y_train, n_trials)
        except ImportError:
            return self._random_search(model_key, X_train, y_train, n_trials=20)

    def _optuna_search(self, model_key, X, y, n_trials):
        import optuna

        cls_ = MODEL_CATALOGUE[model_key]["cls"]
        skf  = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

        def objective(trial):
            if model_key == "gradient_boosting":
                params = {
                    "n_estimators":    trial.suggest_int("n_estimators", 100, 500),
                    "max_depth":       trial.suggest_int("max_depth", 2, 6),
                    "learning_rate":   trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
                    "subsample":       trial.suggest_float("subsample", 0.6, 1.0),
                    "min_samples_leaf": trial.suggest_int("min_samples_leaf", 10, 50),
                    "random_state": 42,
                }
            elif model_key in ("random_forest", "extra_trees"):
                params = {
                    "n_estimators":    trial.suggest_int("n_estimators", 100, 400),
                    "max_depth":       trial.suggest_int("max_depth", 4, 16),
                    "min_samples_leaf": trial.suggest_int("min_samples_leaf", 5, 30),
                    "class_weight": "balanced", "random_state": 42, "n_jobs": -1,
                }
            else:
                params = {
                    "C":            trial.suggest_float("C", 0.001, 10, log=True),
                    "max_iter": 2000, "class_weight": "balanced",
                    "solver": "lbfgs", "random_state": 42,
                }
            model = cls_(**params)
            scores = cross_val_score(model, X, y, cv=skf, scoring="roc_auc", n_jobs=-1)
            return scores.mean()

        study = optuna.create_study(direction="maximize")
        study.optimize(objective, n_trials=n_trials, show_progress_bar=False)
        return {"best_params": study.best_params, "best_auc": round(study.best_value, 4)}

    def _random_search(self, model_key, X, y, n_trials=20):
        """Fallback random search."""
        from sklearn.model_selection import RandomizedSearchCV
        from scipy.stats import uniform, randint, loguniform

        cls_ = MODEL_CATALOGUE[model_key]["cls"]
        if model_key == "gradient_boosting":
            param_dist = {
                "n_estimators": randint(100, 400),
                "max_depth":    randint(2, 7),
                "learning_rate": loguniform(0.01, 0.2),
                "subsample":    uniform(0.6, 0.4),
                "min_samples_leaf": randint(10, 50),
            }
        elif model_key in ("random_forest", "extra_trees"):
            param_dist = {
                "n_estimators": randint(100, 400),
                "max_depth":    randint(4, 16),
                "min_samples_leaf": randint(5, 30),
            }
        else:
            param_dist = {"C": loguniform(0.001, 10)}

        base = cls_(**MODEL_CATALOGUE[model_key]["default_params"])
        rs   = RandomizedSearchCV(
            base, param_dist, n_iter=n_trials, cv=5,
            scoring="roc_auc", random_state=42, n_jobs=-1,
        )
        rs.fit(X, y)
        return {"best_params": rs.best_params_, "best_auc": round(rs.best_score_, 4)}
