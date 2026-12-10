"""External and local-fallback storage for anonymized AsthenoZero survey contributions."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOCAL_SUBMISSIONS_PATH = PROJECT_ROOT / "data" / "submissions" / "submissions.csv"

SUBMISSION_COLUMNS = [
    "submitted_at",
    "consent_dpdp",
    "age_group",
    "screen_time_category",
    "sleep_category",
    "breaks_per_hour_category",
    "primary_device",
    "vision_correction",
    "nightlight_mode",
    "symptom_eye_strain",
    "symptom_headache",
    "symptom_blurred_vision",
    "symptom_dry_eyes",
    "symptom_difficulty_focusing",
    "exploratory_symptom_score",
]


def _get_streamlit_secrets() -> dict[str, Any]:
    """Safely inspect st.secrets without crashing outside a Streamlit runtime."""
    try:
        import streamlit as st

        if hasattr(st, "secrets"):
            return dict(st.secrets)
    except Exception:
        pass
    return {}


def detect_storage_backend() -> tuple[str, bool, str | None]:
    """Identify configured submission storage backend.

    Returns:
        (backend_name, is_local_fallback, warning_message)
    """
    secrets = _get_streamlit_secrets()

    has_sheets = bool(
        secrets.get("gcp_service_account")
        and isinstance(secrets.get("sheets"), dict)
        and (
            secrets["sheets"].get("spreadsheet_id")
            or secrets["sheets"].get("spreadsheet_url")
            or secrets["sheets"].get("spreadsheet_name")
        )
    )
    if has_sheets:
        try:
            import gspread  # noqa: F401
            from google.oauth2.service_account import Credentials  # noqa: F401

            return ("Google Sheets", False, None)
        except ImportError:
            return (
                "Local CSV (Fallback)",
                True,
                "Google Sheets secrets found, but `gspread`/`google-auth` is not installed. Falling back to local CSV, which resets on Streamlit Cloud restarts.",
            )

    has_supabase = bool(
        isinstance(secrets.get("supabase"), dict)
        and secrets["supabase"].get("url")
        and secrets["supabase"].get("key")
    )
    if has_supabase:
        return ("Supabase", False, None)

    return (
        "Local CSV (Fallback)",
        True,
        "External storage (Google Sheets or Supabase) is not configured in `st.secrets`. Using local CSV fallback (`data/submissions/submissions.csv`); data saved locally will be lost when Streamlit Cloud restarts.",
    )


def _open_google_worksheet():
    import gspread
    from google.oauth2.service_account import Credentials

    secrets = _get_streamlit_secrets()
    sa_info = dict(secrets["gcp_service_account"])
    sheets_cfg = dict(secrets["sheets"])
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(sa_info, scopes=scopes)
    client = gspread.authorize(creds)

    if sheets_cfg.get("spreadsheet_id"):
        spreadsheet = client.open_by_key(str(sheets_cfg["spreadsheet_id"]))
    elif sheets_cfg.get("spreadsheet_url"):
        spreadsheet = client.open_by_url(str(sheets_cfg["spreadsheet_url"]))
    else:
        spreadsheet = client.open(str(sheets_cfg["spreadsheet_name"]))

    worksheet_name = sheets_cfg.get("worksheet_name")
    worksheet = (
        spreadsheet.worksheet(str(worksheet_name))
        if worksheet_name
        else spreadsheet.sheet1
    )
    existing_values = worksheet.get_all_values()
    if not existing_values:
        worksheet.append_row(SUBMISSION_COLUMNS, value_input_option="RAW")
    return worksheet


def _supabase_headers(key: str) -> dict[str, str]:
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def _supabase_endpoint() -> tuple[str, dict[str, str]]:
    secrets = _get_streamlit_secrets()
    cfg = dict(secrets["supabase"])
    base_url = str(cfg["url"]).rstrip("/")
    table = str(cfg.get("table", "asthenozero_submissions"))
    key = str(cfg["key"])
    return f"{base_url}/rest/v1/{table}", _supabase_headers(key)


def _empty_submissions_frame() -> pd.DataFrame:
    return pd.DataFrame(columns=SUBMISSION_COLUMNS)


def _normalize_frame(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return _empty_submissions_frame()
    for col in SUBMISSION_COLUMNS:
        if col not in df.columns:
            df[col] = None
    return df[SUBMISSION_COLUMNS].copy()


def load_submissions(
    local_path: Path | None = None,
) -> tuple[pd.DataFrame, str, bool, str | None]:
    """Load saved submissions from configured backend or local CSV fallback."""
    target_path = local_path or LOCAL_SUBMISSIONS_PATH
    backend, is_fallback, warning = detect_storage_backend()

    if backend == "Google Sheets":
        try:
            ws = _open_google_worksheet()
            records = ws.get_all_records()
            df = _normalize_frame(pd.DataFrame(records))
            return df, backend, False, None
        except Exception as exc:
            warning = f"Google Sheets read failed ({exc}). Falling back to local CSV."
            backend = "Local CSV (Fallback)"
            is_fallback = True

    elif backend == "Supabase":
        try:
            url, headers = _supabase_endpoint()
            resp = requests.get(
                url,
                headers=headers,
                params={"select": ",".join(SUBMISSION_COLUMNS), "order": "submitted_at.asc"},
                timeout=15,
            )
            resp.raise_for_status()
            df = _normalize_frame(pd.DataFrame(resp.json()))
            return df, backend, False, None
        except Exception as exc:
            warning = f"Supabase read failed ({exc}). Falling back to local CSV."
            backend = "Local CSV (Fallback)"
            is_fallback = True

    if target_path.exists():
        try:
            df = pd.read_csv(target_path, dtype="string")
            if "exploratory_symptom_score" in df.columns:
                df["exploratory_symptom_score"] = pd.to_numeric(
                    df["exploratory_symptom_score"], errors="coerce"
                )
            return _normalize_frame(df), backend, is_fallback, warning
        except Exception as exc:
            return _empty_submissions_frame(), backend, True, f"Could not read local CSV: {exc}"

    return _empty_submissions_frame(), backend, is_fallback, warning


def _write_local_csv(df: pd.DataFrame, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_suffix(".tmp.csv")
    df.to_csv(tmp_path, index=False, encoding="utf-8")
    os.replace(tmp_path, target_path)


def append_submission(
    row: dict[str, Any],
    local_path: Path | None = None,
) -> tuple[bool, str, bool, str]:
    """Append one anonymized consented submission to external or fallback storage."""
    target_path = local_path or LOCAL_SUBMISSIONS_PATH
    backend, is_fallback, warning = detect_storage_backend()

    record: dict[str, Any] = {
        "submitted_at": row.get("submitted_at")
        or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "consent_dpdp": bool(row.get("consent_dpdp", False)),
        "age_group": str(row["age_group"]),
        "screen_time_category": str(row["screen_time_category"]),
        "sleep_category": str(row["sleep_category"]),
        "breaks_per_hour_category": str(row["breaks_per_hour_category"]),
        "primary_device": str(row["primary_device"]),
        "vision_correction": str(row["vision_correction"]),
        "nightlight_mode": str(row["nightlight_mode"]),
        "symptom_eye_strain": str(row["symptom_eye_strain"]),
        "symptom_headache": str(row["symptom_headache"]),
        "symptom_blurred_vision": str(row["symptom_blurred_vision"]),
        "symptom_dry_eyes": str(row["symptom_dry_eyes"]),
        "symptom_difficulty_focusing": str(row["symptom_difficulty_focusing"]),
        "exploratory_symptom_score": int(row["exploratory_symptom_score"]),
    }

    if backend == "Google Sheets":
        try:
            ws = _open_google_worksheet()
            ws.append_row([record[col] for col in SUBMISSION_COLUMNS], value_input_option="RAW")
            return True, backend, False, "Saved anonymized response to Google Sheets."
        except Exception as exc:
            warning = f"Google Sheets write failed ({exc}); saved to local CSV fallback instead."
            backend = "Local CSV (Fallback)"
            is_fallback = True

    elif backend == "Supabase":
        try:
            url, headers = _supabase_endpoint()
            resp = requests.post(url, headers=headers, json=record, timeout=15)
            resp.raise_for_status()
            return True, backend, False, "Saved anonymized response to Supabase."
        except Exception as exc:
            warning = f"Supabase write failed ({exc}); saved to local CSV fallback instead."
            backend = "Local CSV (Fallback)"
            is_fallback = True

    existing_df, _, _, _ = load_submissions(local_path=target_path)
    updated_df = pd.concat([existing_df, pd.DataFrame([record])], ignore_index=True)
    _write_local_csv(updated_df, target_path)
    note = warning or "Saved anonymized response to local CSV fallback."
    return True, backend, is_fallback, note


def delete_submission_rows(
    indices: list[int],
    local_path: Path | None = None,
) -> tuple[bool, str]:
    """Delete specific rows by 0-based index (used by the Admin view)."""
    if not indices:
        return False, "No rows selected for deletion."

    target_path = local_path or LOCAL_SUBMISSIONS_PATH
    backend, _, _ = detect_storage_backend()
    df, active_backend, _, _ = load_submissions(local_path=target_path)

    valid_indices = sorted({int(i) for i in indices if 0 <= int(i) < len(df)})
    if not valid_indices:
        return False, "Selected row indices are out of range."

    if active_backend == "Google Sheets" and backend == "Google Sheets":
        try:
            ws = _open_google_worksheet()
            # Worksheet row 1 is header, so DataFrame index i corresponds to sheet row i + 2
            for idx in sorted(valid_indices, reverse=True):
                ws.delete_rows(idx + 2)
            return True, f"Deleted {len(valid_indices)} row(s) from Google Sheets."
        except Exception as exc:
            return False, f"Failed to delete rows from Google Sheets: {exc}"

    if active_backend == "Supabase" and backend == "Supabase":
        try:
            url, headers = _supabase_endpoint()
            deleted = 0
            for idx in valid_indices:
                ts = str(df.iloc[idx]["submitted_at"])
                resp = requests.delete(
                    url,
                    headers=headers,
                    params={"submitted_at": f"eq.{ts}"},
                    timeout=15,
                )
                resp.raise_for_status()
                deleted += 1
            return True, f"Deleted {deleted} row(s) from Supabase."
        except Exception as exc:
            return False, f"Failed to delete rows from Supabase: {exc}"

    remaining = df.drop(index=valid_indices).reset_index(drop=True)
    _write_local_csv(remaining, target_path)
    return True, f"Deleted {len(valid_indices)} row(s) from local CSV."
