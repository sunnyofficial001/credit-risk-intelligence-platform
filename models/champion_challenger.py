"""
Champion-Challenger Framework — Enterprise Edition
===================================================
Industry-standard model governance for credit risk.
Supports:
  - A/B traffic routing (champion vs challenger)
  - Performance tracking over time
  - Automated promotion decisions with governance log
  - Multiple challengers
  - Rollback capability
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional, Dict, List
from datetime import datetime
import joblib
from pathlib import Path

from eval.metrics import CreditMetrics


@dataclass
class ModelRecord:
    name:                  str
    version:               str
    model_type:            str
    trained_on:            str
    auc_roc:               float
    ks_statistic:          float
    gini:                  float
    psi:                   Optional[float]
    is_champion:           bool
    deployed_at:           Optional[str] = None
    challenger_traffic_pct: float = 0.0
    brier_score:           Optional[float] = None
    n_train_samples:       Optional[int] = None


@dataclass
class GovernanceLogEntry:
    timestamp:     str
    action:        str    # SET_CHAMPION, SET_CHALLENGER, PROMOTE, ROLLBACK, REJECTED
    model_name:    str
    reason:        str
    approved_by:   str = "automated"
    metrics:       Dict = field(default_factory=dict)


class ChampionChallengerFramework:
    """
    Production champion-challenger framework.
    Routes traffic, tracks performance, automates promotion governance.
    """

    def __init__(self, challenger_traffic_pct: float = 0.10, random_seed: Optional[int] = None):
        self.challenger_traffic_pct = challenger_traffic_pct
        # Dedicated RNG for traffic routing — reproducible and isolated from
        # any other randomness in the process (no global np.random state).
        self._rng = np.random.default_rng(random_seed)
        self.champion:             Optional[object] = None
        self.challenger:           Optional[object] = None
        self.champion_record:      Optional[ModelRecord] = None
        self.challenger_record:    Optional[ModelRecord] = None
        self.previous_champion:    Optional[object] = None          # for rollback
        self.previous_record:      Optional[ModelRecord] = None
        self.governance_log:       List[GovernanceLogEntry] = []
        self.champion_perf_history: List[Dict] = []
        self.challenger_perf_history: List[Dict] = []

    def _log(self, action, model_name, reason, metrics=None):
        entry = GovernanceLogEntry(
            timestamp  = datetime.now().isoformat(),
            action     = action,
            model_name = model_name,
            reason     = reason,
            metrics    = metrics or {},
        )
        self.governance_log.append(entry)
        return entry

    def set_champion(self, model, metrics: CreditMetrics, name: str = "scorecard_v1",
                     version: str = "1.0", n_samples: int = None):
        self.previous_champion = self.champion
        self.previous_record   = self.champion_record
        self.champion = model
        self.champion_record = ModelRecord(
            name=name, version=version, model_type="Scorecard (WoE+LR)",
            trained_on=datetime.now().strftime("%Y-%m-%d"),
            auc_roc=metrics.auc_roc, ks_statistic=metrics.ks_statistic,
            gini=metrics.gini, psi=metrics.psi, brier_score=metrics.brier_score,
            is_champion=True, deployed_at=datetime.now().isoformat(),
            challenger_traffic_pct=0.0, n_train_samples=n_samples,
        )
        self._log("SET_CHAMPION", name, f"Champion set: AUC={metrics.auc_roc:.4f} KS={metrics.ks_statistic:.4f}",
                  metrics.to_dict())
        print(f"[C/C] Champion: {name} | KS={metrics.ks_statistic:.4f} | Gini={metrics.gini:.4f}")

    def set_challenger(self, model, metrics: CreditMetrics, name: str = "challenger_v1",
                       model_type: str = "GradientBoosting", version: str = "1.0"):
        self.challenger = model
        self.challenger_record = ModelRecord(
            name=name, version=version, model_type=model_type,
            trained_on=datetime.now().strftime("%Y-%m-%d"),
            auc_roc=metrics.auc_roc, ks_statistic=metrics.ks_statistic,
            gini=metrics.gini, psi=metrics.psi, brier_score=metrics.brier_score,
            is_champion=False, challenger_traffic_pct=self.challenger_traffic_pct,
        )
        self._log("SET_CHALLENGER", name, f"Challenger set: AUC={metrics.auc_roc:.4f}",
                  metrics.to_dict())
        print(f"[C/C] Challenger: {name} | KS={metrics.ks_statistic:.4f} | Traffic={self.challenger_traffic_pct:.0%}")

    def score(self, X_row: pd.Series, force_champion: bool = False) -> dict:
        """Route to champion or challenger based on traffic split."""
        use_challenger = (
            self.challenger is not None
            and not force_champion
            and self._rng.random() < self.challenger_traffic_pct
        )
        if use_challenger:
            X_df = pd.DataFrame([X_row])
            proba = float(self.challenger.predict_proba(X_df)[:, 1][0])
            return {
                "probability_of_default": round(proba, 6),
                "model_used":  self.challenger_record.name,
                "routing":     "challenger",
            }
        else:
            explanation = self.champion.explain_score(X_row)
            return {**explanation, "model_used": self.champion_record.name, "routing": "champion"}

    def compare(self) -> pd.DataFrame:
        if not self.champion_record or not self.challenger_record:
            return pd.DataFrame()
        rows = []
        for r in [self.champion_record, self.challenger_record]:
            rows.append({
                "Model":         r.name,
                "Type":          r.model_type,
                "AUC-ROC":       round(r.auc_roc, 4),
                "KS Statistic":  round(r.ks_statistic, 4),
                "Gini":          round(r.gini, 4),
                "PSI":           round(r.psi, 4) if r.psi else "—",
                "Brier":         round(r.brier_score, 4) if r.brier_score else "—",
                "Status":        "CHAMPION ✓" if r.is_champion else
                                 f"CHALLENGER ({r.challenger_traffic_pct*100:.0f}% traffic)",
            })
        return pd.DataFrame(rows)

    def should_promote_challenger(
        self,
        min_ks_improvement:   float = 0.02,
        min_gini_improvement: float = 0.02,
        max_psi:              float = 0.20,
        min_auc_improvement:  float = 0.01,
    ) -> tuple:
        if not self.champion_record or not self.challenger_record:
            return False, "No champion or challenger set"

        c  = self.challenger_record
        ch = self.champion_record

        # Stability check
        if c.psi and c.psi > max_psi:
            reason = f"Challenger PSI too high: {c.psi:.4f} > {max_psi}"
            self._log("REJECTED", c.name, reason)
            return False, reason

        ks_imp   = c.ks_statistic - ch.ks_statistic
        gini_imp = c.gini - ch.gini
        auc_imp  = c.auc_roc - ch.auc_roc

        if (ks_imp >= min_ks_improvement and gini_imp >= min_gini_improvement
                and auc_imp >= min_auc_improvement):
            reason = (f"Challenger wins: KS +{ks_imp:.4f}, "
                      f"Gini +{gini_imp:.4f}, AUC +{auc_imp:.4f}")
            return True, reason

        reason = (f"Challenger not significantly better: "
                  f"KS diff={ks_imp:.4f}, Gini diff={gini_imp:.4f}")
        return False, reason

    def promote_challenger(self) -> tuple:
        should, reason = self.should_promote_challenger()
        if should:
            self.previous_champion = self.champion
            self.previous_record   = self.champion_record
            self.champion          = self.challenger
            self.champion_record   = self.challenger_record
            self.champion_record.is_champion = True
            self.champion_record.deployed_at = datetime.now().isoformat()
            self.challenger        = None
            self.challenger_record = None
            self._log("PROMOTE", self.champion_record.name, reason)
            print(f"[C/C] PROMOTED: {self.champion_record.name} — {reason}")
        else:
            self._log("REJECTED", self.challenger_record.name if self.challenger_record else "?", reason)
            print(f"[C/C] NOT PROMOTED: {reason}")
        return should, reason

    def rollback(self) -> bool:
        """Rollback to previous champion (emergency procedure)."""
        if self.previous_champion is None:
            print("[C/C] No previous champion to rollback to.")
            return False
        self.champion        = self.previous_champion
        self.champion_record = self.previous_record
        self.champion_record.is_champion = True
        self._log("ROLLBACK", self.champion_record.name,
                  "Manual rollback to previous champion")
        print(f"[C/C] ROLLBACK: Restored {self.champion_record.name}")
        return True

    def get_governance_log(self) -> pd.DataFrame:
        rows = [{"timestamp": e.timestamp, "action": e.action,
                 "model": e.model_name, "reason": e.reason,
                 "approved_by": e.approved_by} for e in self.governance_log]
        return pd.DataFrame(rows) if rows else pd.DataFrame()

    def save(self, path: str):
        Path(path).mkdir(parents=True, exist_ok=True)
        joblib.dump(self, f"{path}/cc_framework.pkl")

    @classmethod
    def load(cls, path: str) -> "ChampionChallengerFramework":
        return joblib.load(f"{path}/cc_framework.pkl")
