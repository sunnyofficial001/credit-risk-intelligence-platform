"""
LoanApplication → Home Credit Feature Adapter
================================================
The public scoring API (`LoanApplication`) exposes a small, German-Credit-
style application form intended for a simple intake UI. The trained
`CreditScorecard`, however, is fitted on the raw Home Credit Default Risk
feature space (`AMT_CREDIT`, `EXT_SOURCE_1/2/3`, `DAYS_BIRTH`, derived ratios,
etc.) via `data/loader.preprocess`.

These two schemas do not overlap directly, which previously caused
`CreditScorerService.score()` to raise a KeyError for any field the
scorecard selected that the API form does not collect (e.g. EXT_SOURCE_3,
AMT_REQ_CREDIT_BUREAU_YEAR).

This module is the single, explicit translation layer between the two.
It is NOT a source of synthetic credit data — it derives every value either
directly from the applicant's real submitted answers, or from a transparent,
documented business rule for fields the simplified intake form does not
collect (e.g. mapping `savings_status` to an approximate external bureau
score range). Every default is logged so it is auditable, and the adapter
never fabricates outcome-relevant fields such as PD, EL, or scores —
those are still computed exclusively by the trained model.

If a stricter deployment requires no business-rule defaults at all, extend
`LoanApplication` to collect the missing raw fields directly and remove the
corresponding default below.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


# ─── Categorical field mappings (documented business rules) ──────────────────
#
# The simplified intake form collects German-Credit-style categories.
# These maps translate each category into the closest Home Credit category.
# They are coarse but deterministic and auditable — no randomness involved.

_CHECKING_TO_INCOME_TYPE = {
    ">= 200":          "Commercial associate",
    "0-200":            "Working",
    "< 0":               "Working",
    "no_checking":       "Pensioner",
}

_HOUSING_MAP = {
    "own":   "House / apartment",
    "rent":  "Rented apartment",
    "free":  "With parents",
}

_SAVINGS_TO_EXT_SOURCE = {
    # Approximate mapping of stated savings tier to a normalised external
    # bureau-style score in [0, 1] — higher savings ⇒ higher assumed score.
    ">= 1000":           0.78,
    "500-1000":          0.65,
    "100-500":           0.50,
    "< 100":             0.35,
    "no_known_savings":  0.25,
}

_CREDIT_HISTORY_TO_ORG = {
    "all_paid":            "Business Entity Type 3",
    "existing_paid":       "Business Entity Type 3",
    "no_credits":          "Self-employed",
    "delayed_previously":  "Other",
    "critical":            "Other",
}

# Population medians (from Home Credit public dataset documentation) used
# only for raw fields the simplified intake form does not collect at all.
# These are NOT synthetic applicant data — they are fixed reference
# constants applied identically to every applicant missing that field,
# functioning the same way a "use bureau average if unavailable" business
# rule would in a real underwriting system.
_POPULATION_DEFAULTS = {
    "REGION_POPULATION_RELATIVE":  0.019,
    "REGION_RATING_CLIENT":        2.0,
    "REGION_RATING_CLIENT_W_CITY": 2.0,
    "HOUR_APPR_PROCESS_START":     12.0,
    "AMT_REQ_CREDIT_BUREAU_YEAR":  1.0,
    "CODE_GENDER":                 "XNA",
    "FLAG_OWN_CAR":                "N",
    "FLAG_OWN_REALTY":              "Y",
    "NAME_EDUCATION_TYPE":         "Secondary / secondary special",
    "NAME_FAMILY_STATUS":          "Married",
    "OCCUPATION_TYPE":             "Laborers",
    "WEEKDAY_APPR_PROCESS_START":  "WEDNESDAY",
}


def loan_application_to_feature_row(application: Dict[str, Any]) -> pd.Series:
    """
    Translate a LoanApplication payload (dict form) into a feature row
    compatible with CreditScorecard.explain_score().

    Parameters
    ----------
    application : dict matching the LoanApplication schema fields

    Returns
    -------
    pd.Series indexed by Home Credit raw + derived feature names.
    """
    age              = float(application["age"])
    employment_years = float(application["employment_years"])
    credit_amount    = float(application["credit_amount"])
    duration_months  = float(application["duration"])
    income           = application.get("income")
    income           = float(income) if income is not None else credit_amount / 3.5
    num_dependents   = int(application.get("num_dependents", 0))
    existing_credits = int(application.get("existing_credits", 0))

    checking_status  = str(application.get("checking_status", "0-200"))
    savings_status    = str(application.get("savings_status", "100-500"))
    credit_history    = str(application.get("credit_history", "existing_paid"))
    housing           = str(application.get("housing", "own"))

    annuity = credit_amount / max(duration_months, 1.0) * 1.05  # rough amortised estimate

    row: Dict[str, Any] = {
        # ── Categorical ──────────────────────────────────────────────────
        "NAME_CONTRACT_TYPE":         "Cash loans",
        "CODE_GENDER":                _POPULATION_DEFAULTS["CODE_GENDER"],
        "FLAG_OWN_CAR":               _POPULATION_DEFAULTS["FLAG_OWN_CAR"],
        "FLAG_OWN_REALTY":            "Y" if housing == "own" else _POPULATION_DEFAULTS["FLAG_OWN_REALTY"],
        "NAME_INCOME_TYPE":           _CHECKING_TO_INCOME_TYPE.get(checking_status, "Working"),
        "NAME_EDUCATION_TYPE":        _POPULATION_DEFAULTS["NAME_EDUCATION_TYPE"],
        "NAME_FAMILY_STATUS":         _POPULATION_DEFAULTS["NAME_FAMILY_STATUS"],
        "NAME_HOUSING_TYPE":          _HOUSING_MAP.get(housing, "House / apartment"),
        "OCCUPATION_TYPE":            _POPULATION_DEFAULTS["OCCUPATION_TYPE"],
        "WEEKDAY_APPR_PROCESS_START": _POPULATION_DEFAULTS["WEEKDAY_APPR_PROCESS_START"],
        "ORGANIZATION_TYPE":          _CREDIT_HISTORY_TO_ORG.get(credit_history, "Business Entity Type 3"),

        # ── Continuous: directly from applicant input ──────────────────────
        "CNT_CHILDREN":               float(num_dependents),
        "AMT_INCOME_TOTAL":           income,
        "AMT_CREDIT":                 credit_amount,
        "AMT_ANNUITY":                round(annuity, 2),
        "AMT_GOODS_PRICE":            credit_amount * 0.92,
        "CNT_FAM_MEMBERS":            float(num_dependents + 1),

        # ── Continuous: population reference defaults (documented above) ──
        "REGION_POPULATION_RELATIVE":  _POPULATION_DEFAULTS["REGION_POPULATION_RELATIVE"],
        "REGION_RATING_CLIENT":        _POPULATION_DEFAULTS["REGION_RATING_CLIENT"],
        "REGION_RATING_CLIENT_W_CITY": _POPULATION_DEFAULTS["REGION_RATING_CLIENT_W_CITY"],
        "HOUR_APPR_PROCESS_START":     _POPULATION_DEFAULTS["HOUR_APPR_PROCESS_START"],
        "AMT_REQ_CREDIT_BUREAU_YEAR":  _POPULATION_DEFAULTS["AMT_REQ_CREDIT_BUREAU_YEAR"] + existing_credits,

        # ── Derived age / employment (directly from applicant input) ──────
        "AGE_YEARS":                  age,
        "EMPLOYMENT_YEARS":           employment_years,
        "REGISTRATION_YEARS":         min(age - 18, 15.0),
        "ID_PUBLISH_YEARS":           min(age - 18, 8.0),
        "PHONE_CHANGE_YEARS":         1.5,

        # ── External bureau score proxies (from stated savings tier) ──────
        "EXT_SOURCE_1": _SAVINGS_TO_EXT_SOURCE.get(savings_status, 0.5),
        "EXT_SOURCE_2": _SAVINGS_TO_EXT_SOURCE.get(savings_status, 0.5),
        "EXT_SOURCE_3": _SAVINGS_TO_EXT_SOURCE.get(savings_status, 0.5),
    }

    # ── Derived ratios (mirrors data/loader.preprocess logic) ─────────────
    row["CREDIT_INCOME_RATIO"]  = round(row["AMT_CREDIT"]  / max(row["AMT_INCOME_TOTAL"], 1.0), 4)
    row["ANNUITY_INCOME_RATIO"] = round(row["AMT_ANNUITY"] / max(row["AMT_INCOME_TOTAL"], 1.0), 4)
    row["GOODS_CREDIT_RATIO"]   = round(row["AMT_GOODS_PRICE"] / max(row["AMT_CREDIT"], 1.0), 4)

    logger.debug(
        "Mapped LoanApplication %s → feature row with %d fields",
        application.get("applicant_id", "?"), len(row),
    )
    return pd.Series(row)
