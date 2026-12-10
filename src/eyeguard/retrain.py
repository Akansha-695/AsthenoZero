"""Automated validation, self-retraining, quality gating, and versioning for AsthenoZero."""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import joblib
import pandas as pd

from eyeguard.storage import load_submissions
from eyeguard.train_baseline import (
    FEATURES as BASE_FEATURES,
    INPUT_PATH as BASE_DATA_PATH,
    MODEL_OUTPUT as LIVE_MODEL_PATH,
    TARGET,
    evaluate_and_fit,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
VERSIONS_DIR = PROJECT_ROOT / "models" / "versions"
RETRAIN_LOG_PATH = PROJECT_ROOT / "models" / "retrain_log.json"

MIN_NEW_ROWS_FOR_RETRAIN = 20
MIN_ROWS_FOR_NEW_FEATURE = 60
MIN_ROWS_PER_OPTION = 10
MAX_ALLOWED_MAE_REGRESSION = 0.15

BLUE_LIGHT_OPTION = "Blue-light / computer glasses (no power)"

ALLOWED_VALUES: dict[str, set[str]] = {
    "age_group": {"15-18", "19-24", "25-34", "35-45", "45+"},
    "screen_time_category": {
        "Less than 2 hours",
        "2-4 hours",
        "4-6 hours",
        "6-8 hours",
        "More than 8 hours",
    },
    "sleep_category": {
        "Less than 5 hours",
        "5-6 hours",
        "6-7 hours",
        "7-8 hours",
        "More than 8 hours",
    },
    "breaks_per_hour_category": {"0", "1-2", "2-3", "4-5", "5 or more"},
    "primary_device": {"Phone", "Laptop / PC", "Tab", "All roughly equal"},
    "vision_correction": {"Yes", "No", BLUE_LIGHT_OPTION},
    "nightlight_mode": {"Yes", "No"},
}

SYMPTOM_SCORES: dict[str, int] = {
    "Never": 0,
    "Sometimes": 1,
    "Often": 2,
    "Always": 3,
}

SYMPTOM_COLUMNS = [
    "symptom_eye_strain",
    "symptom_headache",
    "symptom_blurred_vision",
    "symptom_dry_eyes",
    "symptom_difficulty_focusing",
]


def _is_truthy_consent(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in {"true", "1", "yes"}


def validate_and_clean_submissions(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only consented, schema-valid, non-duplicate submission rows."""
    if df is None or df.empty:
        return pd.DataFrame(
            columns=list(ALLOWED_VALUES.keys()) + SYMPTOM_COLUMNS + [TARGET]
        )

    work = df.copy()
    required_cols = set(ALLOWED_VALUES.keys()) | set(SYMPTOM_COLUMNS) | {"consent_dpdp"}
    if not required_cols.issubset(set(work.columns)):
        return pd.DataFrame(
            columns=list(ALLOWED_VALUES.keys()) + SYMPTOM_COLUMNS + [TARGET]
        )

    # 1. Consent must be explicitly True
    work = work[work["consent_dpdp"].apply(_is_truthy_consent)].copy()
    if work.empty:
        return work

    # 2. Allowed values only for habits & nightlight
    for col, allowed in ALLOWED_VALUES.items():
        work[col] = work[col].astype("string").str.strip()
        work = work[work[col].isin(allowed)].copy()
        if work.empty:
            return work

    # 3. Symptom answers must all be present and valid
    for col in SYMPTOM_COLUMNS:
        work[col] = work[col].astype("string").str.strip()
        work = work[work[col].isin(set(SYMPTOM_SCORES.keys()))].copy()
        if work.empty:
            return work

    # Recompute exact exploratory symptom score (0-15) without pandas downcast warnings
    scored = pd.DataFrame(
        {col: work[col].map(SYMPTOM_SCORES).astype("int64") for col in SYMPTOM_COLUMNS},
        index=work.index,
    )
    work[TARGET] = scored.sum(axis=1)

    # 4. Drop duplicate submissions (matching all habit + nightlight + symptom values)
    dedup_cols = list(ALLOWED_VALUES.keys()) + SYMPTOM_COLUMNS
    work = work.drop_duplicates(subset=dedup_cols, keep="first").reset_index(drop=True)
    return work


def determine_feature_expansion(valid_new_df: pd.DataFrame) -> tuple[bool, bool]:
    """Determine whether nightlight_mode and blue-light option meet inclusion thresholds.

    Rule: Add new features only when at least 60 rows have them and each option has at least 10 rows.
    """
    n_new = len(valid_new_df)
    if n_new < MIN_ROWS_FOR_NEW_FEATURE:
        return False, False

    nl_counts = valid_new_df["nightlight_mode"].value_counts().to_dict()
    use_nightlight = all(
        int(nl_counts.get(opt, 0)) >= MIN_ROWS_PER_OPTION
        for opt in ALLOWED_VALUES["nightlight_mode"]
    )

    vis_counts = valid_new_df["vision_correction"].value_counts().to_dict()
    learn_blue_light = all(
        int(vis_counts.get(opt, 0)) >= MIN_ROWS_PER_OPTION
        for opt in ALLOWED_VALUES["vision_correction"]
    )
    return use_nightlight, learn_blue_light


def load_retrain_log(log_path: Path | None = None) -> list[dict[str, Any]]:
    path = log_path or RETRAIN_LOG_PATH
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _append_retrain_log(entry: dict[str, Any], log_path: Path | None = None) -> None:
    path = log_path or RETRAIN_LOG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    entries = load_retrain_log(path)
    entries.append(entry)
    tmp_path = path.with_suffix(".tmp.json")
    tmp_path.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    os.replace(tmp_path, path)


def _next_version_number(versions_dir: Path, current_version: int) -> int:
    versions_dir.mkdir(parents=True, exist_ok=True)
    existing_nums: list[int] = [current_version]
    for path in versions_dir.glob("eyeguard_ridge_v*.joblib"):
        m = re.search(r"_v(\d+)\.joblib$", path.name)
        if m:
            existing_nums.append(int(m.group(1)))
    return max(existing_nums) + 1


def ensure_initial_version_backup(
    model_path: Path = LIVE_MODEL_PATH,
    versions_dir: Path = VERSIONS_DIR,
) -> None:
    """Keep a versioned v1 copy of the baseline model so rollback is always possible."""
    if not model_path.exists():
        return
    versions_dir.mkdir(parents=True, exist_ok=True)
    v1_path = versions_dir / "eyeguard_ridge_v1.joblib"
    if not v1_path.exists():
        shutil.copy2(model_path, v1_path)


def get_model_status_summary(
    model_path: Path = LIVE_MODEL_PATH,
    log_path: Path = RETRAIN_LOG_PATH,
    base_data_path: Path = BASE_DATA_PATH,
) -> dict[str, Any]:
    """Return live model version, training row count, retrain date, and last gate result."""
    base_rows = 139
    if base_data_path.exists():
        try:
            base_rows = len(pd.read_csv(base_data_path))
        except Exception:
            pass

    summary: dict[str, Any] = {
        "version": 1,
        "training_rows": base_rows,
        "new_rows_used": 0,
        "last_retrain_date": "Initial baseline",
        "gate_result": "Baseline",
        "gate_reason": "Initial baseline model",
        "uses_nightlight_feature": False,
        "learned_blue_light_option": False,
        "cv_mae": None,
        "cv_mae_sd": None,
        "features": list(BASE_FEATURES),
    }

    if model_path.exists():
        try:
            art = joblib.load(model_path)
            cv = art.get("cv_metrics", {})
            summary.update(
                {
                    "version": int(art.get("version", 1)),
                    "training_rows": int(art.get("training_rows", base_rows)),
                    "new_rows_used": int(art.get("new_rows_used", 0)),
                    "last_retrain_date": str(art.get("last_retrain_date", "Initial baseline")),
                    "gate_result": str(art.get("gate_result", "Baseline")),
                    "gate_reason": str(art.get("gate_reason", "")),
                    "uses_nightlight_feature": bool(art.get("uses_nightlight_feature", False)),
                    "learned_blue_light_option": bool(art.get("learned_blue_light_option", False)),
                    "cv_mae": cv.get("mae_mean"),
                    "cv_mae_sd": cv.get("mae_sd"),
                    "features": list(art.get("features", BASE_FEATURES)),
                }
            )
        except Exception:
            pass

    log_entries = load_retrain_log(log_path)
    if log_entries:
        last_entry = log_entries[-1]
        summary["last_logged_decision"] = last_entry.get("decision", summary["gate_result"])
        summary["last_logged_reason"] = last_entry.get("reason", summary["gate_reason"])
        summary["last_logged_date"] = last_entry.get("date", summary["last_retrain_date"])

    return summary


def maybe_retrain_model(
    *,
    submissions_df: pd.DataFrame | None = None,
    base_data_path: Path = BASE_DATA_PATH,
    model_path: Path = LIVE_MODEL_PATH,
    versions_dir: Path = VERSIONS_DIR,
    log_path: Path = RETRAIN_LOG_PATH,
    local_submissions_path: Path | None = None,
    force: bool = False,
    evaluator: Callable[..., dict[str, Any]] = evaluate_and_fit,
) -> dict[str, Any]:
    """Check retraining eligibility, run CV quality gate, and atomically update model if accepted."""
    if not base_data_path.exists():
        return {"status": "error", "decision": "error", "reason": f"Missing base data: {base_data_path}"}
    if not model_path.exists():
        return {"status": "error", "decision": "error", "reason": f"Missing live model: {model_path}"}

    ensure_initial_version_backup(model_path=model_path, versions_dir=versions_dir)
    current_artifact = joblib.load(model_path)
    current_version = int(current_artifact.get("version", 1))
    last_new_rows_used = int(current_artifact.get("new_rows_used", 0))
    current_mae = float(current_artifact["cv_metrics"]["mae_mean"])

    if submissions_df is None:
        raw_subs, _, _, _ = load_submissions(local_path=local_submissions_path)
    else:
        raw_subs = submissions_df

    valid_new = validate_and_clean_submissions(raw_subs)
    total_valid_new = len(valid_new)
    delta_new = total_valid_new - last_new_rows_used

    if not force and delta_new < MIN_NEW_ROWS_FOR_RETRAIN:
        return {
            "status": "skipped",
            "decision": "skipped",
            "valid_new_rows": total_valid_new,
            "new_since_last_train": max(0, delta_new),
            "needed": MIN_NEW_ROWS_FOR_RETRAIN,
            "reason": (
                f"Need at least {MIN_NEW_ROWS_FOR_RETRAIN} new valid rows since last training "
                f"(currently {max(0, delta_new)} new valid rows)."
            ),
        }

    base_df = pd.read_csv(base_data_path)
    use_nightlight, learn_blue_light = determine_feature_expansion(valid_new)

    active_features = list(BASE_FEATURES)
    if use_nightlight:
        active_features.append("nightlight_mode")

    base_prep = base_df.copy()
    if use_nightlight and "nightlight_mode" not in base_prep.columns:
        base_prep["nightlight_mode"] = "Unknown"

    new_prep = valid_new.copy()
    if not learn_blue_light and not new_prep.empty:
        new_prep["vision_correction"] = new_prep["vision_correction"].replace(
            {BLUE_LIGHT_OPTION: "No"}
        )

    keep_cols = list(dict.fromkeys(active_features + [TARGET]))
    combined_df = pd.concat(
        [base_prep[keep_cols], new_prep[keep_cols]],
        ignore_index=True,
    )

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    try:
        eval_out = evaluator(
            combined_df,
            feature_columns=active_features,
            target_column=TARGET,
        )
    except Exception as exc:
        entry = {
            "date": now_iso,
            "version": current_version,
            "rows_used": int(len(combined_df)),
            "new_valid_rows": int(total_valid_new),
            "decision": "rejected",
            "reason": f"Evaluation failed: {exc}",
        }
        _append_retrain_log(entry, log_path=log_path)
        return {"status": "rejected", **entry}

    metrics_by_model = eval_out["metrics_by_model"]
    baseline_mae = float(metrics_by_model["Mean baseline"]["mae_mean"])
    candidate_mae = float(metrics_by_model["Ridge regression"]["mae_mean"])

    beats_baseline = candidate_mae < baseline_mae
    within_regression_budget = candidate_mae <= (current_mae + MAX_ALLOWED_MAE_REGRESSION)
    accepted = beats_baseline and within_regression_budget

    if not accepted:
        reasons = []
        if not beats_baseline:
            reasons.append(
                f"Candidate MAE ({candidate_mae:.3f}) did not beat mean baseline ({baseline_mae:.3f})"
            )
        if not within_regression_budget:
            reasons.append(
                f"Candidate MAE ({candidate_mae:.3f}) exceeded current model ({current_mae:.3f}) + {MAX_ALLOWED_MAE_REGRESSION:.2f}"
            )
        reason_text = "; ".join(reasons)
        entry = {
            "date": now_iso,
            "version": current_version,
            "rows_used": int(len(combined_df)),
            "new_valid_rows": int(total_valid_new),
            "baseline_mae": round(baseline_mae, 4),
            "previous_mae": round(current_mae, 4),
            "candidate_mae": round(candidate_mae, 4),
            "decision": "rejected",
            "reason": reason_text,
            "features_used": active_features,
            "learned_blue_light_option": learn_blue_light,
        }
        _append_retrain_log(entry, log_path=log_path)
        return {"status": "rejected", **entry}

    new_version = _next_version_number(versions_dir, current_version)
    reason_text = (
        f"Accepted: CV MAE {candidate_mae:.3f} beats baseline ({baseline_mae:.3f}) "
        f"and stays within {MAX_ALLOWED_MAE_REGRESSION:.2f} of v{current_version} ({current_mae:.3f})."
    )
    new_artifact = {
        "model": eval_out["final_model"],
        "features": active_features,
        "target": TARGET,
        "cv_metrics": metrics_by_model["Ridge regression"],
        "baseline_metrics": metrics_by_model["Mean baseline"],
        "rf_metrics": metrics_by_model.get("Random Forest", {}),
        "version": new_version,
        "training_rows": int(len(combined_df)),
        "new_rows_used": int(total_valid_new),
        "last_retrain_date": now_iso,
        "gate_result": "Accepted",
        "gate_reason": reason_text,
        "uses_nightlight_feature": use_nightlight,
        "learned_blue_light_option": learn_blue_light,
        "ridge_importance": eval_out.get("ridge_importance", {}),
    }

    versions_dir.mkdir(parents=True, exist_ok=True)
    versioned_path = versions_dir / f"eyeguard_ridge_v{new_version}.joblib"
    joblib.dump(new_artifact, versioned_path)

    model_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_model_path = model_path.parent / f".{model_path.name}.tmp"
    joblib.dump(new_artifact, tmp_model_path)
    os.replace(tmp_model_path, model_path)

    entry = {
        "date": now_iso,
        "version": new_version,
        "rows_used": int(len(combined_df)),
        "new_valid_rows": int(total_valid_new),
        "baseline_mae": round(baseline_mae, 4),
        "previous_mae": round(current_mae, 4),
        "candidate_mae": round(candidate_mae, 4),
        "decision": "accepted",
        "reason": reason_text,
        "features_used": active_features,
        "learned_blue_light_option": learn_blue_light,
    }
    _append_retrain_log(entry, log_path=log_path)
    return {"status": "accepted", **entry}


def list_model_versions(versions_dir: Path = VERSIONS_DIR) -> list[dict[str, Any]]:
    if not versions_dir.exists():
        return []
    versions: list[dict[str, Any]] = []
    for path in sorted(versions_dir.glob("eyeguard_ridge_v*.joblib")):
        m = re.search(r"_v(\d+)\.joblib$", path.name)
        ver = int(m.group(1)) if m else 0
        try:
            art = joblib.load(path)
            versions.append(
                {
                    "version": int(art.get("version", ver)),
                    "path": path,
                    "training_rows": int(art.get("training_rows", 139)),
                    "cv_mae": float(art.get("cv_metrics", {}).get("mae_mean", 0.0)),
                    "last_retrain_date": str(art.get("last_retrain_date", "Unknown")),
                }
            )
        except Exception:
            continue
    return sorted(versions, key=lambda item: item["version"], reverse=True)


def rollback_model_version(
    target_version: int,
    model_path: Path = LIVE_MODEL_PATH,
    versions_dir: Path = VERSIONS_DIR,
    log_path: Path = RETRAIN_LOG_PATH,
) -> tuple[bool, str]:
    """Restore a saved model version safely (Admin Undo)."""
    source_path = versions_dir / f"eyeguard_ridge_v{target_version}.joblib"
    if not source_path.exists():
        return False, f"Version v{target_version} archive was not found."

    artifact = joblib.load(source_path)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    artifact["gate_result"] = f"Rolled back to v{target_version}"
    artifact["gate_reason"] = f"Manual admin rollback to v{target_version} on {now_iso}."

    tmp_path = model_path.parent / f".{model_path.name}.tmp"
    joblib.dump(artifact, tmp_path)
    os.replace(tmp_path, model_path)

    _append_retrain_log(
        {
            "date": now_iso,
            "version": target_version,
            "rows_used": int(artifact.get("training_rows", 139)),
            "new_valid_rows": int(artifact.get("new_rows_used", 0)),
            "decision": "rollback",
            "reason": f"Admin rolled back live model to v{target_version}.",
        },
        log_path=log_path,
    )
    return True, f"Restored live model to v{target_version}."
