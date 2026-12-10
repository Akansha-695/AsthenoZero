"""AsthenoZero: Digital Eye Strain Screening, Blink Diagnostics & Evidence-Based Ergonomics.

Provides exploratory survey risk estimation with self-training pipeline,
opt-in in-memory webcam blink monitoring, habit diary analytics, 20-20-20 timer,
eye relaxation routines, Ayurvedic & traditional remedies with verified evidence grades,
India Practo doctor finder, full references, and DPDP 2023 privacy controls.
"""

from __future__ import annotations

import hmac
import io
import re
import sys
import time
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from eyeguard.analytics import (  # noqa: E402
    build_symptom_correlation_chart,
    build_trend_chart,
    calculate_diary_kpis,
    get_cohort_comparison,
)
from eyeguard.blink_monitor import BlinkMonitor  # noqa: E402
from eyeguard.care_content import CARE_TIP_SECTIONS, URGENT_GUIDANCE  # noqa: E402
from eyeguard.clinical_pathology import (  # noqa: E402
    calculate_divergence_index,
    get_ophthalmic_dietary_protocol,
    get_vulnerable_conditions,
)
from eyeguard.evidence import (  # noqa: E402
    AYURVEDIC_REMEDIES,
    EVIDENCE_GRADES,
    MEDICAL_DISCLAIMER,
    VERIFIED_SOURCE_LIST,
    format_source_links_html,
    get_grade_meta,
)
from eyeguard.eye_exercises import (  # noqa: E402
    EYE_EXERCISES,
    render_blink_squeeze_animation,
    render_figure_eight_animation,
)
from eyeguard.gamification import (  # noqa: E402
    award_coins,
    ensure_gamification_state,
    notify_activity_completed,
    render_gamification_sidebar,
    render_strict_rehab_alert,
    render_top_navbar_badges,
)
from eyeguard.recommendations import analyze_risk_factors  # noqa: E402
from eyeguard.report_generator import generate_clinical_html_report  # noqa: E402
from eyeguard.retrain import (  # noqa: E402
    BLUE_LIGHT_OPTION,
    get_model_status_summary,
    list_model_versions,
    load_retrain_log,
    maybe_retrain_model,
    rollback_model_version,
)
from eyeguard.sound_alerts import trigger_audio_chime  # noqa: E402
from eyeguard.storage import (  # noqa: E402
    append_submission,
    delete_submission_rows,
    detect_storage_backend,
    load_submissions,
)
from eyeguard.theme import get_clinical_theme_css, render_risk_gauge_svg  # noqa: E402


MODEL_PATH = PROJECT_ROOT / "models" / "eyeguard_ridge.joblib"
MANUAL_PATH = PROJECT_ROOT / "output" / "pdf" / "eyeguard_user_manual.pdf"

AGE_GROUPS = ["15-18", "19-24", "25-34", "35-45", "45+"]
SCREEN_TIME = [
    "Less than 2 hours",
    "2-4 hours",
    "4-6 hours",
    "6-8 hours",
    "More than 8 hours",
]
SLEEP = [
    "Less than 5 hours",
    "5-6 hours",
    "6-7 hours",
    "7-8 hours",
    "More than 8 hours",
]
BREAKS = ["0", "1-2", "2-3", "4-5", "5 or more"]
DEVICES = ["Phone", "Laptop / PC", "Tab", "All roughly equal"]
VISION_CORRECTION = ["No", "Yes", BLUE_LIGHT_OPTION]
NIGHTLIGHT_OPTIONS = ["Yes", "No"]

SYMPTOMS = [
    ("Eye strain or tiredness", "symptom_eye_strain"),
    ("Headache", "symptom_headache"),
    ("Blurred vision", "symptom_blurred_vision"),
    ("Dry or irritated eyes", "symptom_dry_eyes"),
    ("Difficulty focusing after screen use", "symptom_difficulty_focusing"),
]
FREQUENCY_VALUES = ["Never", "Sometimes", "Often", "Always"]
FREQUENCY_SCORES = {answer: score for score, answer in enumerate(FREQUENCY_VALUES)}

INDIAN_CITIES = [
    "Select a city...",
    "Delhi",
    "Mumbai",
    "Bangalore",
    "Hyderabad",
    "Chennai",
    "Kolkata",
    "Pune",
    "Ahmedabad",
    "Chandigarh",
    "Jaipur",
    "Lucknow",
    "Dehradun",
    "Shimla",
    "Solan",
    "Noida",
    "Gurgaon",
]

DOCTOR_SPECIALITIES = {
    "Ophthalmologist (eye doctor)": "ophthalmologist",
    "Optometrist (eye test / glasses)": "optometrist",
}

UI_COPY: dict[str, dict[str, str]] = {
    "English": {
        "tagline": "Exploratory Digital Eye Strain Screening, Blink Checks & Evidence-Based Ergonomics",
        "disclaimer": MEDICAL_DISCLAIMER,
        "risk_header": "📊 Clinical Symptom & Habit Risk Assessment",
        "doctor_header": "🩺 Find a Doctor (India)",
        "remedies_header": "🌿 Ayurvedic & Traditional Remedies",
        "refs_header": "📚 Scientific References & Evidence Summary",
        "dpdp_title": "Privacy Notice (India DPDP Act 2023)",
        "dpdp_body": (
            "Your habit inputs and symptom ratings are evaluated locally in your browser session. "
            "No personal identifiers (no name, email, phone number, or user ID) are collected or stored. "
            "If you explicitly check the optional contribution box, only your anonymous habit and symptom selections are saved to improve the exploratory model."
        ),
    },
    "हिन्दी (Hindi)": {
        "tagline": "डिजिटल आई स्ट्रेन जांच, लाइव ब्लिंक टेस्ट और प्रमाण-आधारित नेत्र सुरक्षा",
        "disclaimer": "केवल जानकारी के लिए। यह कोई चिकित्सकीय निदान या उपचार नहीं है। (Information only. Not a diagnosis or treatment.)",
        "risk_header": "📊 लक्षण और स्क्रीन आदत जोखिम मूल्यांकन (Clinical Risk Assessment)",
        "doctor_header": "🩺 डॉक्टर खोजें — Find a Doctor (भारत)",
        "remedies_header": "🌿 आयुर्वेदिक और पारंपरिक उपाय (Ayurvedic & Traditional Remedies)",
        "refs_header": "📚 वैज्ञानिक संदर्भ और प्रमाण सारांश (References)",
        "dpdp_title": "गोपनीयता सूचना (भारत DPDP अधिनियम 2023)",
        "dpdp_body": (
            "आपकी आदतें और लक्षण केवल आपके ब्राउज़र सत्र में जांचे जाते हैं। "
            "कोई व्यक्तिगत पहचान (नाम, ईमेल, फ़ोन या आईडी) एकत्र या संग्रहीत नहीं की जाती है। "
            "केवल आपकी स्पष्ट सहमति देने पर ही अनाम आदत और लक्षण डेटा मॉडल सुधार के लिए सहेजा जाता है।"
        ),
    },
}


def build_practo_url(city: str, speciality_label: str) -> str:
    """Construct a safe Practo directory URL containing only city and speciality."""
    cleaned_city = (city or "").strip()
    if not cleaned_city or cleaned_city == "Select a city...":
        return "https://www.practo.com/"

    city_slug = re.sub(r"[^a-z0-9-]+", "-", cleaned_city.lower()).strip("-")
    if not city_slug:
        return "https://www.practo.com/"

    spec_slug = DOCTOR_SPECIALITIES.get(speciality_label, "ophthalmologist")
    return f"https://www.practo.com/{city_slug}/{spec_slug}"


@st.cache_resource
def load_model(model_path: str, modified_time: float) -> dict:
    del modified_time
    return joblib.load(model_path)


def _get_lang_text(key: str) -> str:
    lang = st.session_state.get("ui_language", "English")
    return UI_COPY.get(lang, UI_COPY["English"]).get(key, UI_COPY["English"][key])


def _get_configured_admin_password() -> str | None:
    try:
        if "admin" in st.secrets and "password" in st.secrets["admin"]:
            return str(st.secrets["admin"]["password"])
        if "admin_password" in st.secrets:
            return str(st.secrets["admin_password"])
    except Exception:
        pass
    return None


def _run_startup_retrain_once() -> None:
    """Check storage on app startup so container restarts preserve retrained state."""
    if st.session_state.get("_startup_retrain_checked", False):
        return
    st.session_state["_startup_retrain_checked"] = True
    try:
        res = maybe_retrain_model(force=False)
        if res.get("status") == "accepted":
            load_model.clear()
            st.session_state["_startup_retrain_notice"] = (
                f"Startup retrain updated live model to v{res['version']} (N={res['rows_used']})."
            )
    except Exception:
        pass


def _ensure_session_state() -> None:
    st.session_state.setdefault("ui_language", "English")
    st.session_state.setdefault("blink_monitor", None)
    st.session_state.setdefault("last_blink_report", None)
    st.session_state.setdefault("habit_entries", [])
    st.session_state.setdefault("paired_exports", [])
    st.session_state.setdefault("timer_running", False)
    st.session_state.setdefault("timer_deadline", None)
    st.session_state.setdefault("timer_started_at", None)
    st.session_state.setdefault("timer_duration", 0)
    st.session_state.setdefault("timer_kind", "")
    st.session_state.setdefault("timer_paused_remaining", 0)
    st.session_state.setdefault("timer_complete", False)
    st.session_state.setdefault("last_risk_assessment", None)
    st.session_state.setdefault("audio_enabled", True)
    st.session_state.setdefault("exercises_completed_today", 0)
    st.session_state.setdefault("strict_interlock", False)
    st.session_state.setdefault("admin_authenticated", False)
    ensure_gamification_state()


def _render_evidence_legend(dark: bool = True) -> None:
    chips = []
    for meta in EVIDENCE_GRADES.values():
        bg = meta["bg_dark"] if dark else meta["bg_light"]
        fg = "#F8FAFC" if dark else meta["text_light"]
        chips.append(
            f'<span style="display:inline-block; background:{bg}; border:1px solid {meta["color"]}; '
            f'color:{fg}; font-size:0.74rem; padding:4px 9px; border-radius:6px; margin:3px 6px 3px 0;">'
            f'<strong style="color:{meta["color"]};">{meta["label"]}:</strong> {meta["description"]}</span>'
        )
    st.html(
        f'<div style="margin: 8px 0 14px 0;">'
        f'<div style="font-size:0.78rem; font-weight:700; color:#94A3B8; text-transform:uppercase; margin-bottom:4px;">Evidence Grade Legend</div>'
        f'{"".join(chips)}</div>'
    )


def _render_admin_panel() -> None:
    with st.expander("🔐 Admin: Submissions & Model Control", expanded=False):
        configured_pw = _get_configured_admin_password()
        if not configured_pw:
            st.info(
                "Admin password not configured. Add `[admin]` with `password = \"...\"` in "
                "`.streamlit/secrets.toml` or Streamlit Cloud Secrets to enable admin management."
            )
            return

        if not st.session_state.get("admin_authenticated", False):
            entered_pw = st.text_input("Admin Password", type="password", key="admin_pw_input")
            if st.button("Unlock Admin Panel", use_container_width=True, key="admin_unlock_btn"):
                if hmac.compare_digest(entered_pw, configured_pw):
                    st.session_state["admin_authenticated"] = True
                    st.rerun()
                else:
                    st.error("Incorrect admin password.")
            return

        if st.button("Lock Admin Panel", use_container_width=True, key="admin_lock_btn"):
            st.session_state["admin_authenticated"] = False
            st.rerun()

        subs_df, backend_name, is_fallback, warn_msg = load_submissions()
        st.caption(f"Storage backend: **{backend_name}** | Saved rows: **{len(subs_df)}**")
        if is_fallback and warn_msg:
            st.warning(warn_msg)

        if not subs_df.empty:
            display_df = subs_df.reset_index().rename(columns={"index": "Row #"})
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            delete_indices = st.multiselect(
                "Select Row # to Delete",
                options=list(range(len(subs_df))),
                key="admin_delete_rows_select",
            )
            if st.button("🗑️ Delete Selected Row(s)", use_container_width=True, key="admin_delete_btn"):
                ok, msg = delete_submission_rows(delete_indices)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        else:
            st.caption("No new user-contributed rows saved yet.")

        st.markdown("**Retrain & Rollback Controls**")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            if st.button("⚡ Force Retrain", use_container_width=True, key="admin_force_retrain"):
                res = maybe_retrain_model(force=True)
                load_model.clear()
                if res.get("status") == "accepted":
                    st.success(f"Retrained -> v{res['version']} (MAE {res['candidate_mae']:.3f})")
                elif res.get("status") == "rejected":
                    st.warning(f"Gate rejected candidate: {res.get('reason')}")
                else:
                    st.info(res.get("reason", "Retrain check finished."))
                st.rerun()
        with col_r2:
            if st.button("📏 Check 20-Row Gate", use_container_width=True, key="admin_check_retrain"):
                res = maybe_retrain_model(force=False)
                load_model.clear()
                st.info(f"Result: {res.get('status')} — {res.get('reason')}")

        versions = list_model_versions()
        if versions:
            ver_options = [v["version"] for v in versions]
            target_ver = st.selectbox(
                "Undo / Rollback Version",
                options=ver_options,
                format_func=lambda v: f"v{v}",
                key="admin_rollback_select",
            )
            if st.button("↩️ Restore Selected Version", use_container_width=True, key="admin_rollback_btn"):
                ok, msg = rollback_model_version(int(target_ver))
                load_model.clear()
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        logs = load_retrain_log()
        if logs:
            st.markdown("**Recent Retrain Log**")
            st.dataframe(pd.DataFrame(logs[-8:][::-1]), use_container_width=True, hide_index=True)


def _render_sidebar(model_status: dict) -> None:
    with st.sidebar:
        st.html(
            """<div style="display:flex; align-items:center; gap:12px; margin-bottom: 10px; padding: 4px 0;">
<div style="width:42px; height:42px; border-radius:12px; background:linear-gradient(135deg, #0284C7, #06B6D4); display:flex; align-items:center; justify-content:center; font-size:22px; box-shadow:0 0 18px rgba(6,182,212,0.45); border:1px solid rgba(255,255,255,0.2);">👁️</div>
<div>
<div style="font-size:1.2rem; font-weight:800; color:#FFFFFF; letter-spacing:-0.03em;">AsthenoZero</div>
<div style="font-size:0.68rem; font-weight:700; color:#38BDF8; letter-spacing:0.08em; text-transform:uppercase;">Precision Suite v2.5 Pro</div>
</div>
</div>"""
        )

        # Optional Hindi language toggle (Change 7F)
        lang_choice = st.radio(
            "🌐 Language / भाषा",
            ["English", "हिन्दी (Hindi)"],
            index=0 if st.session_state.get("ui_language", "English") == "English" else 1,
            horizontal=True,
            key="sidebar_lang_radio",
        )
        st.session_state["ui_language"] = lang_choice

        st.caption(_get_lang_text("disclaimer"))
        st.divider()

        render_gamification_sidebar()

        st.divider()
        st.markdown("### 🔔 Audio Alerts & Chimes")
        audio_toggle = st.checkbox(
            "Enable chime on timer completion",
            value=st.session_state["audio_enabled"],
            help="Plays a synthetic Web Audio chime when the timer finishes.",
            key="sidebar_audio_chk",
        )
        st.session_state["audio_enabled"] = audio_toggle

        if st.button("🔔 Test Notification Chime", use_container_width=True, key="sidebar_test_chime"):
            trigger_audio_chime("focus_complete")
            st.toast("Playing synthetic medical chime...", icon="🔔")

        st.divider()
        mae_text = f"{model_status['cv_mae']:.2f}" if model_status.get("cv_mae") is not None else "2.40"
        st.markdown("### 🤖 Live Model Status")
        st.html(
            f"""<div class="clinical-card" style="padding: 12px 14px !important; margin-bottom: 10px !important;">
<div style="font-size: 0.79rem; line-height: 1.75; color: #CBD5E1;">
<div><span style="color:#38BDF8; font-weight:700;">● Version:</span> v{model_status['version']} (Ridge)</div>
<div><span style="color:#34D399; font-weight:700;">● Training Rows:</span> N = {model_status['training_rows']}</div>
<div><span style="color:#FBBF24; font-weight:700;">● CV MAE:</span> {mae_text} pts</div>
<div><span style="color:#A78BFA; font-weight:700;">● Last Retrain:</span> {model_status['last_retrain_date']}</div>
<div><span style="color:#38BDF8; font-weight:700;">● Gate Result:</span> {model_status['gate_result']}</div>
</div>
</div>"""
        )

        with st.expander(f"🔒 {_get_lang_text('dpdp_title')}", expanded=False):
            st.write(_get_lang_text("dpdp_body"))

        _render_admin_panel()

        st.divider()
        st.markdown("### 📚 User Guide")
        if MANUAL_PATH.exists():
            st.download_button(
                "📥 Download User Manual (PDF)",
                data=MANUAL_PATH.read_bytes(),
                file_name="asthenozero_user_manual.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="sidebar_manual_dl",
            )

        st.html(
            """<div style="font-size: 0.74rem; color: #94A3B8; line-height: 1.6; padding: 6px 4px 2px 4px; border-top: 1px solid rgba(255,255,255,0.08); margin-top: 8px;">
<div><strong>Author:</strong> <span style="color:#F8FAFC; font-weight:600;">Akansha Kashyap</span></div>
<div style="margin-top: 3px;"><a href="https://www.linkedin.com/in/akansha-kashyap-b6a32b362" target="_blank" style="color:#38BDF8; text-decoration:none; font-weight:500;">🔗 View LinkedIn Profile</a></div>
<div style="font-size: 0.68rem; color: #64748B; margin-top: 3px;">License: MIT License &bull; &copy; 2026</div>
</div>"""
        )


def _render_hero_banner(model_status: dict) -> None:
    streak_badges = render_top_navbar_badges()
    mae_val = f"{model_status['cv_mae']:.2f}" if model_status.get("cv_mae") is not None else "2.40"
    st.html(
        f"""<div class="premium-navbar">
<div class="brand-identity">
<div class="brand-logo-icon">👁️</div>
<div>
<div class="brand-title">AsthenoZero <span class="pro-pill">PRO CLINICAL v2.5</span></div>
<div class="brand-tagline">{_get_lang_text('tagline')}</div>
</div>
</div>
<div class="telemetry-badges">
{streak_badges}
<span class="telemetry-pill">● Ridge v{model_status['version']} (N={model_status['training_rows']}, MAE {mae_val})</span>
<span class="telemetry-pill">● Zero Camera Frame Storage</span>
</div>
</div>"""
    )


def _render_survey_estimate(model_status: dict) -> None:
    st.markdown(f"### {_get_lang_text('risk_header')}")
    st.write(
        "Evaluate your daily digital device habits to estimate your exploratory digital eye strain "
        "band, review habit indicators, and download an evidence-graded report."
    )
    st.caption(f"⚕️ **{MEDICAL_DISCLAIMER}**")

    if not MODEL_PATH.exists():
        st.error(
            "The local Ridge model artifact was not found. Please run "
            "`python src\\eyeguard\\train_baseline.py` in PowerShell to generate it."
        )
        return

    artifact = load_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime)
    model = artifact["model"]
    cv_metrics = artifact["cv_metrics"]
    model_features = list(artifact.get("features", []))
    uses_nightlight_feature = bool(
        artifact.get("uses_nightlight_feature", "nightlight_mode" in model_features)
    )
    learned_blue_light_option = bool(artifact.get("learned_blue_light_option", False))
    training_rows = int(model_status.get("training_rows", 139))

    backend_name, is_fallback, fallback_warning = detect_storage_backend()
    if is_fallback and fallback_warning:
        st.warning(fallback_warning)

    preset_choice = st.selectbox(
        "⚡ Quick Occupational Archetype (Auto-Fill Profile)",
        [
            "Custom Profile (Manual Selection)",
            "Software Engineer / Data Analyst (10+ hrs screen, 6h sleep, Laptop)",
            "Student / Mobile Focus (8 hrs screen, Phone/Tab, irregular sleep)",
            "Office Executive (7 hrs screen, Laptop, 7h sleep, Glasses)",
            "Ergonomically Mindful (3 hrs screen, 8h sleep, frequent breaks)",
        ],
        index=0,
        key="preset_archetype",
    )

    if "Software Engineer" in preset_choice:
        def_age, def_screen, def_sleep, def_breaks, def_device, def_vis = 2, 4, 1, 1, 1, 1
    elif "Student" in preset_choice:
        def_age, def_screen, def_sleep, def_breaks, def_device, def_vis = 1, 3, 0, 0, 0, 0
    elif "Office Executive" in preset_choice:
        def_age, def_screen, def_sleep, def_breaks, def_device, def_vis = 2, 3, 2, 1, 1, 1
    elif "Ergonomically Mindful" in preset_choice:
        def_age, def_screen, def_sleep, def_breaks, def_device, def_vis = 2, 1, 3, 3, 1, 0
    else:
        def_age, def_screen, def_sleep, def_breaks, def_device, def_vis = 1, 3, 2, 1, 1, 0

    col_inputs, col_gauge = st.columns([1.1, 1], gap="large")

    with col_inputs:
        with st.form("survey_clinical_form"):
            st.markdown("#### Patient Habit Profile")
            age_group = st.selectbox("Age Cohort", AGE_GROUPS, index=def_age)
            screen_time = st.selectbox("Average Daily Screen Exposure", SCREEN_TIME, index=def_screen)
            sleep = st.selectbox("Nightly Sleep Duration", SLEEP, index=def_sleep)
            breaks = st.selectbox("Micro-Breaks Per Hour of Continuous Screen Use", BREAKS, index=def_breaks)
            device = st.selectbox("Primary Screen Device", DEVICES, index=def_device)
            vision_correction = st.selectbox(
                "Do you wear glasses?",
                VISION_CORRECTION,
                index=def_vis,
                help=(
                    "Select 'Yes' for prescription glasses/contacts, 'No' for no corrective lenses, "
                    "or 'Blue-light / computer glasses (no power)'."
                ),
            )
            wears_contact_lenses = st.checkbox(
                "I wear contact lenses (optional — shows contact-lens hygiene guidance)",
                value=False,
            )
            if not learned_blue_light_option:
                st.caption(
                    f"Note: '{BLUE_LIGHT_OPTION}' is not yet learned by the model and is mapped to 'No' "
                    "for prediction while saved raw for future retraining. Per Cochrane (2023), blue-light lenses may not reduce eye strain."
                )

            nightlight_mode = st.selectbox(
                "Do you use the Nightlight / night mode option while using your device?",
                NIGHTLIGHT_OPTIONS,
                index=1,
                help="Saved for future model training once threshold is reached. Does not currently alter prediction.",
            )
            st.caption(
                "Note: Nightlight / night mode is saved with submissions and not used as a model input yet. "
                "Lab research (Schollhorn et al., 2023) linked lower evening melanopic screen light to sleep onset, "
                "not reduced eye strain."
            )

            with st.expander("🤝 Contribute my response to improve the model (Optional)", expanded=False):
                st.info(
                    f"**{_get_lang_text('dpdp_title')}:** If checked, only your anonymous habit choices above and "
                    "the 5 symptom frequency ratings below are stored (storage: "
                    f"`{backend_name}`). **No name, email, phone number, or personal ID is collected.**"
                )
                contribute_consent = st.checkbox(
                    "I consent to contribute my anonymized habit & symptom answers to improve the AsthenoZero model (DPDP Act 2023).",
                    value=False,
                    key="contribute_consent_chk",
                )
                symptom_answers = {
                    col: st.selectbox(label, FREQUENCY_VALUES, index=0, key=f"contrib_{col}")
                    for label, col in SYMPTOMS
                }

            calculate_btn = st.form_submit_button(
                "🩺 Compute Clinical Assessment",
                type="primary",
                use_container_width=True,
            )

    if calculate_btn or st.session_state.get("last_risk_assessment") is None:
        vision_for_model = vision_correction
        used_blue_light_fallback = False
        if vision_correction == BLUE_LIGHT_OPTION and not learned_blue_light_option:
            vision_for_model = "No"
            used_blue_light_fallback = True

        model_payload: dict[str, list[str]] = {
            "age_group": [age_group],
            "screen_time_category": [screen_time],
            "sleep_category": [sleep],
            "breaks_per_hour_category": [breaks],
            "primary_device": [device],
            "vision_correction": [vision_for_model],
        }
        if uses_nightlight_feature:
            model_payload["nightlight_mode"] = [nightlight_mode]

        input_row = pd.DataFrame(model_payload)
        predicted_score = float(model.predict(input_row)[0])
        predicted_score = max(0.0, min(15.0, predicted_score))

        habit_dict = {
            "age_group": age_group,
            "screen_time_category": screen_time,
            "sleep_category": sleep,
            "breaks_per_hour_category": breaks,
            "primary_device": device,
            "vision_correction": vision_correction,
            "nightlight_mode": nightlight_mode,
            "wears_contact_lenses": wears_contact_lenses,
            "used_blue_light_fallback": used_blue_light_fallback,
        }
        analysis = analyze_risk_factors(
            age_group=age_group,
            screen_time=screen_time,
            sleep=sleep,
            breaks=breaks,
            device=device,
            vision_correction=vision_correction,
            estimated_score=predicted_score,
            nightlight_mode=nightlight_mode,
        )
        st.session_state["last_risk_assessment"] = {
            "habit_dict": habit_dict,
            "analysis": analysis,
            "predicted_score": predicted_score,
        }
        st.session_state["survey_prediction"] = {"predicted_score": predicted_score}

        if calculate_btn:
            award_coins(10, "Clinical Risk Assessment")
            if contribute_consent:
                total_sym = sum(FREQUENCY_SCORES[val] for val in symptom_answers.values())
                submission_row = {
                    "submitted_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "consent_dpdp": True,
                    "age_group": age_group,
                    "screen_time_category": screen_time,
                    "sleep_category": sleep,
                    "breaks_per_hour_category": breaks,
                    "primary_device": device,
                    "vision_correction": vision_correction,
                    "nightlight_mode": nightlight_mode,
                    **symptom_answers,
                    "exploratory_symptom_score": total_sym,
                }
                ok, used_backend, used_fb, save_msg = append_submission(submission_row)
                if ok:
                    st.session_state["last_contribution_notice"] = (
                        "warning" if used_fb else "success",
                        save_msg,
                    )
                    retrain_res = maybe_retrain_model(force=False)
                    if retrain_res.get("status") == "accepted":
                        load_model.clear()
                        st.session_state["last_retrain_toast"] = (
                            f"Model retrained automatically -> v{retrain_res['version']} (N={retrain_res['rows_used']})!"
                        )
                    elif retrain_res.get("status") == "rejected":
                        st.session_state["last_retrain_toast"] = (
                            f"Retrain candidate rejected by quality gate: {retrain_res.get('reason')}"
                        )

    if "last_contribution_notice" in st.session_state:
        lvl, msg = st.session_state.pop("last_contribution_notice")
        if lvl == "warning":
            st.warning(msg)
        else:
            st.success(msg)

    if "last_retrain_toast" in st.session_state:
        st.info(st.session_state.pop("last_retrain_toast"))

    cached = st.session_state.get("last_risk_assessment")
    if cached:
        analysis = cached["analysis"]
        habit_dict = cached["habit_dict"]
        score = cached["predicted_score"]

        if habit_dict.get("vision_correction") == BLUE_LIGHT_OPTION and habit_dict.get("used_blue_light_fallback"):
            st.info(
                f"ℹ️ **{BLUE_LIGHT_OPTION}** is not yet learned by the model, so it was mapped to **'No'** "
                "for this prediction while preserving your raw selection for future retraining."
            )

        with col_gauge:
            st.markdown("#### Exploratory Strain Meter")
            st.html(render_risk_gauge_svg(score))

            screen_hours_map = {
                "Less than 2 hours": 1.5,
                "2-4 hours": 3.0,
                "4-6 hours": 5.0,
                "6-8 hours": 7.0,
                "More than 8 hours": 9.5,
            }
            sleep_hours_map = {
                "Less than 5 hours": 4.5,
                "5-6 hours": 5.5,
                "6-7 hours": 6.5,
                "7-8 hours": 7.5,
                "More than 8 hours": 8.5,
            }
            extra_df, _, _, _ = load_submissions()
            cohort_comp = get_cohort_comparison(
                screen_hours=screen_hours_map.get(habit_dict["screen_time_category"], 6.0),
                sleep_hours=sleep_hours_map.get(habit_dict["sleep_category"], 7.0),
                extra_rows=extra_df if not extra_df.empty else None,
            )
            live_cohort_n = max(training_rows, cohort_comp.get("cohort_size", training_rows))

            st.html(
                f"""<div class="clinical-card" style="margin-top: 14px; font-size: 0.88rem;">
<div style="font-weight: 700; color: #38BDF8; margin-bottom: 8px; font-size:0.95rem;">📊 Research Cohort Benchmark</div>
<div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid rgba(255,255,255,0.06);">
<span style="color:#94A3B8;">Screen Exposure:</span>
<span style="font-weight:700; color:#F8FAFC;">{cohort_comp['screen_percentile']}</span>
</div>
<div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid rgba(255,255,255,0.06);">
<span style="color:#94A3B8;">Sleep Duration:</span>
<span style="font-weight:700; color:#F8FAFC;">{cohort_comp['sleep_percentile']}</span>
</div>
<div style="font-size: 0.75rem; color: #64748B; margin-top: 8px;">
Percentiles calibrated against N = {live_cohort_n} survey responses.
</div>
</div>"""
            )

        st.markdown("---")
        st.markdown("#### Behavioral Risk & Protective Indicators")
        factor_col1, factor_col2 = st.columns(2, gap="medium")

        with factor_col1:
            st.html(
                """<div style="font-size: 0.95rem; font-weight: 700; color: #F87171; margin-bottom: 10px;">⚠️ Contributory Habit Drivers</div>"""
            )
            drivers = analysis.get("risk_drivers", [])
            if drivers:
                for driver in drivers:
                    st.html(
                        f"""<div class="clinical-card" style="border-left: 4px solid #EF4444 !important; background: rgba(239, 68, 68, 0.08) !important; padding: 14px 18px !important; margin-bottom: 10px !important;">
<div style="display:flex; justify-content:space-between; align-items:center;">
<span style="font-weight: 700; font-size: 0.92rem; color: #F8FAFC;">{driver['factor']}</span>
<span style="font-size: 0.7rem; background: rgba(239, 68, 68, 0.2); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.4); padding: 2px 8px; border-radius: 20px; font-weight:700;">{driver['impact']} IMPACT</span>
</div>
<div style="font-size: 0.84rem; color: #CBD5E1; margin-top: 6px; line-height:1.5;">{driver['detail']}</div>
</div>"""
                    )
            else:
                st.info("No primary behavioral risk drivers detected in current habits.")

        with factor_col2:
            st.html(
                """<div style="font-size: 0.95rem; font-weight: 700; color: #34D399; margin-bottom: 10px;">🛡️ Protective Visual Habits</div>"""
            )
            protectives = analysis.get("protective_factors", [])
            if protectives:
                for prot in protectives:
                    st.html(
                        f"""<div class="clinical-card" style="border-left: 4px solid #10B981 !important; background: rgba(16, 185, 129, 0.08) !important; padding: 14px 18px !important; margin-bottom: 10px !important;">
<div style="font-weight: 700; font-size: 0.92rem; color: #F8FAFC;">{prot['factor']}</div>
<div style="font-size: 0.84rem; color: #CBD5E1; margin-top: 6px; line-height:1.5;">{prot['detail']}</div>
</div>"""
                    )
            else:
                st.info("Consider adopting regular micro-breaks and screen-free sleep routines.")

        # Tailored Action Plan with verified source badges
        st.markdown("---")
        st.markdown("#### 📋 Evidence-Referenced Action Plan")
        for rec in analysis.get("clinical_recommendations", []):
            priority_color = "#EF4444" if rec["priority"] == "High" else "#06B6D4"
            src_html = format_source_links_html(rec.get("source_ids", []), dark=True)
            st.html(
                f"""<div class="clinical-card" style="border-left: 4px solid {priority_color} !important; padding: 16px 20px !important; margin-bottom: 12px !important;">
<div style="display:flex; justify-content: space-between; align-items:center; flex-wrap:wrap; gap:6px;">
<span style="font-size: 0.72rem; font-weight: 800; text-transform: uppercase; color: {priority_color}; letter-spacing:0.06em;">
{rec['category']} &bull; {rec['priority']} Priority
</span>
</div>
<div style="font-weight: 700; font-size: 1.05rem; color: #F8FAFC; margin: 6px 0;">{rec['title']}</div>
<div style="font-size: 0.88rem; color: #CBD5E1; line-height: 1.6; margin-bottom: 8px;">{rec['action']}</div>
<div>{src_html}</div>
</div>"""
            )

        # Report Export & Model Diagnostics
        st.markdown("---")
        report_col1, report_col2 = st.columns([1, 1], gap="medium")
        with report_col1:
            st.markdown("#### 📄 Printable Assessment Report")
            st.caption(
                f"{MEDICAL_DISCLAIMER} Includes habit table, remedies with inline illustrations, and full references."
            )

            report_html = generate_clinical_html_report(
                habit_data=habit_dict,
                risk_analysis=analysis,
                blink_data=st.session_state.get("last_blink_report"),
                model_status=model_status,
            )
            st.download_button(
                "📥 Download Clinical Report (HTML / Printable PDF)",
                data=report_html.encode("utf-8"),
                file_name=f"asthenozero_clinical_report_{date.today().isoformat()}.html",
                mime="text/html",
                type="primary",
                use_container_width=True,
            )

        with report_col2:
            st.markdown("#### 🔍 Live Model Diagnostics")
            st.html(
                f"""<div class="clinical-card" style="font-size: 0.85rem; color: #94A3B8;">
<div style="padding:4px 0;"><span style="color:#F8FAFC; font-weight:600;">&bull; Model Version:</span> v{model_status['version']} (L2 Ridge, alpha=5.0)</div>
<div style="padding:4px 0;"><span style="color:#F8FAFC; font-weight:600;">&bull; Training Rows:</span> N = {training_rows} survey responses</div>
<div style="padding:4px 0;"><span style="color:#F8FAFC; font-weight:600;">&bull; Cross-Validation MAE:</span> {cv_metrics['mae_mean']:.2f} &plusmn; {cv_metrics['mae_sd']:.2f} score points</div>
<div style="padding:4px 0;"><span style="color:#F8FAFC; font-weight:600;">&bull; Last Retrain Date:</span> {model_status['last_retrain_date']}</div>
<div style="padding:4px 0;"><span style="color:#F8FAFC; font-weight:600;">&bull; Last Gate Result:</span> {model_status['gate_result']}</div>
</div>"""
            )

        # Sub-tabs: Eye Comfort Tiers & Evidence-Graded Diet
        st.markdown("---")
        st.markdown("### 🧬 Eye Comfort Areas & Nutrition Evidence")
        vulnerable_conditions = get_vulnerable_conditions(habit_dict, score)
        diet_plan = get_ophthalmic_dietary_protocol(habit_dict, score)

        care_tab_conditions, care_tab_nutrition = st.tabs(
            [
                f"🩺 Eye Comfort Indicators ({len(vulnerable_conditions)} Areas)",
                f"🥗 Eye Nutrition & Diet ({len(diet_plan)} Items)",
            ]
        )

        with care_tab_conditions:
            st.caption(
                f"**{MEDICAL_DISCLAIMER}** Indicators below show Low / Moderate / High habit-based tiers — **not** medical probabilities."
            )
            cond_cols = st.columns(2)
            for idx, cond in enumerate(vulnerable_conditions):
                with cond_cols[idx % 2]:
                    badge_color = cond.get("badge_color", "#F59E0B")
                    tier = cond.get("risk_tier", "Moderate")
                    tags = cond.get("visual_tags", [])
                    tag_chips = "".join(
                        f'<span style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.14); color:#E2E8F0; font-size:0.75rem; padding:2px 8px; border-radius:12px; margin:2px 4px 2px 0; display:inline-block;">{t}</span>'
                        for t in tags
                    )
                    src_chips = format_source_links_html(cond.get("source_ids", []), dark=True)

                    st.html(
                        f"""<div class="clinical-card" style="border-left: 4px solid {badge_color} !important; margin-bottom: 8px !important;">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 6px; gap:8px;">
    <strong style="color:#F8FAFC; font-size:1.0rem;">{cond['icon']} {cond['name']}</strong>
    <span style="font-size:0.72rem; font-weight:800; color:{badge_color}; text-transform:uppercase; background:rgba(0,0,0,0.3); padding:3px 8px; border-radius:4px; border:1px solid {badge_color};">{tier} Tier</span>
</div>
<div style="font-size:0.72rem; color:#94A3B8; font-style:italic; margin-bottom:8px;">{cond.get('tier_note', '')}</div>
<div style="font-size:0.86rem; color:#CBD5E1; line-height:1.45; margin-bottom:8px;">{cond['short_summary']}</div>
<div style="margin-bottom:8px;">{tag_chips}</div>
<div style="font-size:0.8rem; background:rgba(16,185,129,0.12); border:1px solid rgba(16,185,129,0.3); border-radius:6px; padding:7px 10px; color:#D1FAE5; margin-bottom:8px;">
    <strong style="color:#34D399;">Practical Step:</strong> {cond['rx_short']}
</div>
<div>{src_chips}</div>
</div>"""
                    )

                    with st.expander(f"🔽 Details & Symptoms • {cond['name']}", expanded=False):
                        bullets = "".join(f"<li>{s}</li>" for s in cond["hallmark_symptoms"])
                        st.html(
                            f"""<div style="background:rgba(0,0,0,0.25); border-left:3px solid {badge_color}; border-radius:6px; padding:12px;">
<div style="font-size:0.86rem; color:#CBD5E1; line-height:1.55; margin-bottom:8px;">{cond['etiology']}</div>
<ul style="color:#94A3B8; font-size:0.82rem; margin:0 0 8px 18px; line-height:1.5;">{bullets}</ul>
<div style="font-size:0.82rem; color:#D1FAE5;"><strong>Guidance:</strong> {cond['prevention']}</div>
</div>"""
                        )

        with care_tab_nutrition:
            st.warning(f"⚕️ **{MEDICAL_DISCLAIMER}** Ask a qualified doctor before taking dietary supplements.")
            _render_evidence_legend(dark=True)

            diet_cols = st.columns(2)
            for idx, d_item in enumerate(diet_plan):
                with diet_cols[idx % 2]:
                    grade_meta = get_grade_meta(d_item.get("grade", "General health"))
                    food_chips = "".join(
                        f'<span style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.12); color:#F1F5F9; font-size:0.75rem; padding:2px 7px; border-radius:10px; margin:2px 3px 2px 0; display:inline-block;">{fc}</span>'
                        for fc in d_item.get("food_chips", [])
                    )
                    src_chips = format_source_links_html(d_item.get("source_ids", []), dark=True)

                    st.html(
                        f"""<div class="clinical-card" style="border-left: 4px solid {grade_meta['color']} !important; margin-bottom: 10px !important;">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; gap:8px;">
    <strong style="color:#F8FAFC; font-size:1.0rem;">{d_item['icon']} {d_item['nutrient']}</strong>
    <span style="font-size:0.72rem; font-weight:800; color:{grade_meta['color']}; background:{grade_meta['bg_dark']}; padding:2px 8px; border-radius:4px; border:1px solid {grade_meta['color']};">Grade: {grade_meta['label']}</span>
</div>
<div style="font-size:0.84rem; color:#F8FAFC; font-weight:600; margin-bottom:6px;">{d_item['benefit_icon']} {d_item['benefit']}</div>
<div style="font-size:0.78rem; color:#94A3B8; margin-bottom:6px;"><strong>Note:</strong> {d_item['dosage']}</div>
<div style="margin-bottom:8px;">{food_chips}</div>
<div style="font-size:0.82rem; color:#CBD5E1; line-height:1.5; margin-bottom:8px;">{d_item['clinical_mechanism']}</div>
<div>{src_chips}</div>
</div>"""
                    )

        # Subjective-Objective Divergence Index
        st.markdown("---")
        st.markdown("#### 🔬 Survey vs. Webcam Blink Check")
        st.caption("Compares your habit risk estimate against your webcam blink check when both are completed:")

        blink_rep = st.session_state.get("last_blink_report")
        blink_rate_val = blink_rep.get("blink_rate") if blink_rep else None
        pump_eff_val = blink_rep.get("meibomian_pump_efficiency") if blink_rep else None
        divergence = calculate_divergence_index(score, blink_rate_val, pump_eff_val)

        if divergence["has_camera_data"]:
            st.html(
                f"""<div class="clinical-card" style="border-left: 4px solid {divergence['badge_color']} !important;">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; flex-wrap:wrap; gap:8px;">
    <strong style="font-size:1.05rem; color:#F8FAFC;">Observed Comparison</strong>
    <span style="font-size:0.75rem; font-weight:800; color:{divergence['badge_color']}; text-transform:uppercase; background:rgba(0,0,0,0.3); padding:3px 10px; border-radius:4px; border:1px solid {divergence['badge_color']};">{divergence['quadrant']}</span>
</div>
<div style="font-size:0.88rem; color:#CBD5E1; line-height:1.55;">{divergence['interpretation']}</div>
</div>"""
            )
        else:
            st.info(divergence["interpretation"])


def _render_blink_status(monitor: BlinkMonitor) -> None:
    @st.fragment(run_every=1)
    def status_panel() -> None:
        snapshot = monitor.snapshot()
        phase = snapshot["phase"]

        if phase == "waiting_for_face":
            st.info("📡 Camera feed initialized. Center your face in good lighting to begin calibration.")
        elif phase == "calibrating":
            st.info("🔬 Calibrating baseline eye landmarks. Maintain a relaxed, natural forward gaze.")
            st.progress(snapshot["progress"], text=f"Ocular Calibration: {snapshot['seconds_remaining']} sec remaining")
        elif phase == "reading":
            st.info("📖 Standardized reading in progress. Read comfortably and blink naturally.")
            st.progress(snapshot["progress"], text=f"Diagnostic Test: {snapshot['seconds_remaining']} sec remaining")
            col_b1, col_b2, col_b3, col_b4 = st.columns(4)
            col_b1.metric("Blinks Detected", snapshot["blink_count"])
            col_b2.metric("Complete / Partial", f"{snapshot.get('complete_blinks', 0)} / {snapshot.get('incomplete_blinks', 0)}")
            col_b3.metric("Screen Distance Proxy", f"{snapshot.get('distance_inches', 22.0)} in")
            col_b4.metric("Ambient Light Proxy", f"{snapshot.get('ambient_lux_proxy', 110):.0f}")
        elif phase == "complete":
            st.success("✅ Standardized 60-second reading check complete.")
            if snapshot["blink_rate"] is None:
                st.warning(
                    "Insufficient tracking coverage to calculate a reliable blink frequency. "
                    "Ensure adequate front lighting and re-test."
                )
                st.metric("Tracking Coverage", f"{snapshot['coverage_percent']:.0f}%")
            else:
                m1, m2, m3, m4 = st.columns(4)
                rate = snapshot["blink_rate"]
                m1.metric("Blink Frequency", f"{rate:.1f} / min", delta="Steady" if rate >= 14 else "Reduced", delta_color="normal" if rate >= 14 else "inverse")
                m2.metric("Full-Blink Ratio", f"{snapshot.get('meibomian_pump_efficiency', 100.0):.0f}%")
                m3.metric("Distance Proxy", f"{snapshot.get('distance_inches', 22.0)} in", delta=snapshot.get("posture_tier", "Optimal"), delta_color="normal" if snapshot.get("posture_tier") == "Optimal" else "inverse")
                m4.metric("Ambient Contrast", f"{snapshot.get('ambient_lux_proxy', 110):.0f}", delta=f"{snapshot.get('contrast_stress', 'Optimal')}", delta_color="normal" if snapshot.get("contrast_stress") == "Optimal" else "inverse")

                if rate < 8:
                    clinical_badge = "<span class='status-pill-badge badge-high'>● Reduced Blink Frequency (&lt; 8/min)</span>"
                    clinical_text = "Observed blink rate was low during reading. Remember to blink fully and take short visual breaks."
                elif rate < 14:
                    clinical_badge = "<span class='status-pill-badge badge-moderate'>● Moderate Blink Frequency (8-14/min)</span>"
                    clinical_text = "Typical screen-reading blink pattern. Periodic full blinks and breaks support surface comfort."
                else:
                    clinical_badge = "<span class='status-pill-badge badge-low'>● Steady Blink Frequency (&ge; 14/min)</span>"
                    clinical_text = "Steady blink rate maintained during the reading check."

                st.html(
                    f"""<div class="clinical-card" style="margin-top: 14px;">
<div style="margin-bottom: 8px;">{clinical_badge}</div>
<div style="font-size: 0.9rem; color: #E2E8F0; line-height: 1.6;">{clinical_text}</div>
</div>"""
                )

                if st.session_state.get("last_blink_report") != snapshot:
                    st.session_state["last_blink_report"] = snapshot
                    notify_activity_completed("diagnostic")
                else:
                    st.session_state["last_blink_report"] = snapshot
            if snapshot["error"]:
                st.caption(f"Telemetry warning: {snapshot['error']}")
        elif phase == "calibration_failed":
            st.error("❌ Calibration failed. Unable to establish stable eye landmarks. Please check front lighting.")
        elif phase == "camera_timeout":
            st.warning("⏱️ Face detection timeout. Face was not continuously visible. Reset and re-align.")
        elif phase == "idle":
            st.caption("Camera ready. Click 'Begin Diagnostic Test' below.")

        _render_paired_export(st.session_state.get("last_blink_report"))

    status_panel()


def _render_paired_export(report: dict | None) -> None:
    with st.expander("🔬 Optional Anonymous Paired-Data Research Export"):
        st.write(
            "Enables downloading an anonymous paired habit, symptom, and blink record locally. "
            "Data remains in browser session memory until downloaded by you. Restricted to adults aged 18+."
        )
        if not report or report.get("phase") != "complete" or report.get("blink_rate") is None:
            st.info("Complete a valid blink test first to generate a research export record.")
            return

        with st.form("paired_export_form"):
            adult = st.checkbox("I confirm I am 18 years of age or older.")
            consent = st.checkbox("I freely agree to generate an anonymous local research export.")
            age_band = st.selectbox("Age Bracket", ["18-24", "25-34", "35-45", "45+"])
            screen_time = st.selectbox("Daily Screen Time", SCREEN_TIME, key="pair_screen")
            sleep = st.selectbox("Nightly Sleep", SLEEP, key="pair_sleep")
            breaks = st.selectbox("Hourly Breaks", BREAKS, key="pair_breaks")
            device = st.selectbox("Primary Display", DEVICES, key="pair_device")
            vision = st.selectbox("Glasses / Vision Correction", VISION_CORRECTION, key="pair_vision")
            symptoms = {
                column: st.selectbox(label, FREQUENCY_VALUES, key=f"pair_{column}")
                for label, column in SYMPTOMS
            }
            add_export = st.form_submit_button("Generate Paired Research Row", type="primary")

        if add_export:
            if not adult or not consent:
                st.error("Both adult status confirmation and research consent are required.")
            else:
                row = {
                    "sample_id": str(uuid.uuid4()),
                    "test_date": date.today().isoformat(),
                    "age_band": age_band,
                    "screen_time_category": screen_time,
                    "sleep_category": sleep,
                    "breaks_per_hour_category": breaks,
                    "primary_device": device,
                    "vision_correction": vision,
                    **symptoms,
                    "exploratory_symptom_score": sum(
                        FREQUENCY_SCORES[value] for value in symptoms.values()
                    ),
                    "blink_rate_per_minute": round(float(report["blink_rate"]), 3),
                    "blink_count": int(report["blink_count"]),
                    "valid_tracking_seconds": round(float(report["valid_seconds"]), 2),
                    "tracking_coverage_percent": round(float(report["coverage_percent"]), 1),
                    "test_type": "standardized_60_second_reading",
                }
                st.session_state["paired_exports"].append(row)
                st.success("Paired row compiled in local session memory.")

        rows = st.session_state["paired_exports"]
        if rows:
            paired = pd.DataFrame(rows)
            st.download_button(
                "📥 Download Paired Dataset CSV",
                data=paired.to_csv(index=False).encode("utf-8"),
                file_name="eyeguard_paired_blink_survey_data.csv",
                mime="text/csv",
                help="Saves CSV locally. Never uploaded externally.",
            )


def _render_blink_test() -> None:
    st.markdown("### 👁️ Live Blink Diagnostic Suite")
    st.write(
        "Observational webcam check measuring blink frequency and full-blink ratio during a 60-second reading passage."
    )

    with st.expander("🔬 Background Rationale (Verified Sources)", expanded=False):
        st.markdown(
            """
            - Concentrated digital screen use is associated with reduced spontaneous blink rate and incomplete blinking (Sheppard & Wolffsohn, 2018; TFOS DEWS II, 2017).
            - Lighting, glasses reflections, and webcam angle affect landmark detection, so treat results as a personal reflection check rather than a medical test.
            """
        )
        st.html(format_source_links_html(["sheppard_2018", "tfos_dews2_2017"], dark=True))

    st.html(
        """<div class="clinical-card" style="border-left: 4px solid #06B6D4 !important; padding: 14px 18px !important; margin: 14px 0 !important;">
<div style="display:flex; gap:10px; align-items:center;">
<span style="font-size:1.3rem;">🔒</span>
<div style="font-size:0.86rem; color:#E2E8F0; line-height:1.5;">
<strong>Privacy Guarantee:</strong> Video frames are processed in-memory via MediaPipe. AsthenoZero never records, saves, or stores camera frames.
</div>
</div>
</div>"""
    )

    camera_consent = st.checkbox(
        "I understand the in-memory camera processing protocol and give consent to activate the camera widget.",
        key="camera_consent_chk",
    )
    if not camera_consent:
        st.info("The camera stream remains inactive until explicit consent is given above.")
        return

    monitor = st.session_state.get("blink_monitor")
    if monitor is None:
        monitor = BlinkMonitor()
        st.session_state["blink_monitor"] = monitor

    try:
        monitor.initialize()
        from streamlit_webrtc import RTCConfiguration, webrtc_streamer

        rtc_config = RTCConfiguration(
            {
                "iceServers": [
                    {"urls": ["stun:stun.l.google.com:19302"]},
                    {"urls": ["stun:stun1.l.google.com:19302"]},
                    {"urls": ["stun:stun2.l.google.com:19302"]},
                ]
            }
        )
    except Exception as error:
        st.error(f"Could not initialize computer vision subsystem: {error}")
        return

    col_cam, col_task = st.columns([1, 1.2], gap="large")

    with col_cam:
        st.markdown("#### Live Vision Stream")

        def process_frame(frame):
            return monitor.process_frame(frame)

        context = webrtc_streamer(
            key="eyeguard-blink-camera",
            video_frame_callback=process_frame,
            rtc_configuration=rtc_config,
            media_stream_constraints={
                "video": {"width": {"ideal": 640}, "height": {"ideal": 480}},
                "audio": False,
            },
        )

        b_start, b_reset = st.columns(2)
        with b_start:
            if st.button(
                "🚀 Begin Diagnostic Test",
                type="primary",
                disabled=not bool(context.state.playing),
                use_container_width=True,
                key="blink_start_btn",
            ):
                monitor.start_test()
                st.session_state["last_blink_report"] = None
        with b_reset:
            if st.button("🔄 Reset Diagnostic", use_container_width=True, key="blink_reset_btn"):
                monitor.reset()
                st.session_state["last_blink_report"] = None

        if not context.state.playing:
            st.caption("Press 'START' in the camera widget above to launch your webcam.")

    with col_task:
        st.markdown("#### Standardized Reading Task")
        st.caption("Read the passage below at a natural pace during the 60-second check.")

        acc1, acc2 = st.columns(2)
        with acc1:
            font_choice = st.selectbox(
                "Reading Typography Size",
                ["Standard (15px)", "Large (18px)", "High Legibility (21px)"],
                index=0,
                key="reading_font_choice",
            )
        with acc2:
            high_contrast = st.toggle("High Contrast Mode", value=False, key="reading_contrast_toggle")

        font_size = "15px" if "Standard" in font_choice else ("18px" if "Large" in font_choice else "21px")
        bg_color = "rgba(10, 15, 29, 0.95)" if high_contrast else "rgba(15, 23, 42, 0.85)"
        text_color = "#38BDF8" if high_contrast else "#E2E8F0"

        st.html(
            f"""<div class="reading-passage-luxury" style="background: {bg_color}; color: {text_color}; font-size: {font_size}; max-height: 400px; overflow-y: auto;">
Digital screens play a central role in study, work, and daily communication. During concentrated reading on monitors or handheld devices, visual attention naturally shifts toward steady fixation on dense text and fine details, while voluntary posture and viewing distance often drift closer over time.
<br><br>
Research on computer vision syndrome indicates that sustained screen tasks are commonly associated with reduced spontaneous blink rate and more partial blinks, which can contribute to faster tear evaporation and tired or irritated eyes. Regular visual pauses — such as briefly shifting gaze toward a distant object — help break uninterrupted close-up focusing.
<br><br>
Good lighting balance, minimal window glare, and comfortable text size make extended reading noticeably easier on the eyes. If persistent eye pain, redness, or blurry vision continues despite comfortable workstation setup and breaks, an exam by an optometrist or ophthalmologist is recommended.
<br><br>
Read this short passage at your normal everyday pace while facing your webcam naturally.
</div>"""
        )

    st.markdown("---")
    _render_blink_status(monitor)


def _read_diary_upload(uploaded_file) -> list[dict]:
    frame = pd.read_csv(io.BytesIO(uploaded_file.getvalue()))
    required = ["date", "screen_hours", "sleep_hours", "breaks", "symptom_score"]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"Diary CSV missing required columns: {', '.join(sorted(missing))}")
    frame = frame[required].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise").dt.date.astype(str)
    for column in ["screen_hours", "sleep_hours", "breaks", "symptom_score"]:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    if frame[["screen_hours", "sleep_hours", "breaks"]].isna().any().any():
        raise ValueError("Missing values in mandatory numeric columns.")
    if (frame["screen_hours"] < 0).any() or (frame["sleep_hours"] < 0).any():
        raise ValueError("Screen and sleep values cannot be negative.")
    if (frame["screen_hours"] > 24).any() or (frame["sleep_hours"] > 24).any():
        raise ValueError("Hours cannot exceed 24 per day.")
    if (frame["breaks"] < 0).any():
        raise ValueError("Break count cannot be negative.")
    return frame.to_dict(orient="records")


def _render_habit_diary() -> None:
    st.markdown("### 📈 Longitudinal Habit Diary & Visual Wellness Analytics")
    st.write(
        "Track your daily screen hours, sleep, break adherence, and discomfort scores locally in this session."
    )

    kpis = calculate_diary_kpis(st.session_state["habit_entries"])

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.html(
            f"""<div class="metric-tile" style="border-top-color: #38BDF8;">
<div class="metric-tile-label">Days Logged</div>
<div class="metric-tile-value">{kpis['total_days']}</div>
<div class="metric-tile-sub">Session history</div>
</div>"""
        )
    with k2:
        st.html(
            f"""<div class="metric-tile" style="border-top-color: #06B6D4;">
<div class="metric-tile-label">Mean Screen</div>
<div class="metric-tile-value">{kpis['avg_screen']:.1f}<span style="font-size:1rem; color:#94A3B8;">h/d</span></div>
<div class="metric-tile-sub">Daily exposure</div>
</div>"""
        )
    with k3:
        st.html(
            f"""<div class="metric-tile" style="border-top-color: #10B981;">
<div class="metric-tile-label">Mean Sleep</div>
<div class="metric-tile-value">{kpis['avg_sleep']:.1f}<span style="font-size:1rem; color:#94A3B8;">h/n</span></div>
<div class="metric-tile-sub">Nightly sleep</div>
</div>"""
        )
    with k4:
        st.html(
            f"""<div class="metric-tile" style="border-top-color: #F59E0B;">
<div class="metric-tile-label">Breaks / Hour</div>
<div class="metric-tile-value">{kpis['avg_breaks']:.1f}</div>
<div class="metric-tile-sub">Visual pauses</div>
</div>"""
        )
    with k5:
        score_color = "#10B981" if kpis["health_score"] >= 80 else ("#F59E0B" if kpis["health_score"] >= 60 else "#EF4444")
        st.html(
            f"""<div class="metric-tile" style="border-top-color: {score_color};">
<div class="metric-tile-label">Wellness Index</div>
<div class="metric-tile-value" style="color: {score_color};">{kpis['health_score']}<span style="font-size:1rem; color:#94A3B8;">/100</span></div>
<div class="metric-tile-sub">Habit summary</div>
</div>"""
        )

    with st.expander("🎯 Daily Screen Exposure Budget", expanded=False):
        budget_col1, budget_col2 = st.columns([1, 1.2])
        with budget_col1:
            screen_budget = st.slider(
                "Personal Daily Screen Target (Hours)",
                min_value=3.0,
                max_value=12.0,
                value=7.0,
                step=0.5,
                key="diary_screen_budget_slider",
            )
        with budget_col2:
            avg_screen = kpis["avg_screen"]
            usage_pct = min(100.0, (avg_screen / screen_budget) * 100) if screen_budget > 0 else 0
            if avg_screen > screen_budget:
                st.warning(f"Mean logged screen time ({avg_screen:.1f}h) exceeds your {screen_budget:.1f}h personal target.")
            else:
                st.success(f"Mean logged screen time ({avg_screen:.1f}h) is within your {screen_budget:.1f}h personal target ({usage_pct:.0f}%).")

    d_btn1, d_btn2 = st.columns([1.2, 1])
    with d_btn1:
        if st.button("✨ Load 14-Day Sample History", use_container_width=True, key="diary_load_sample_btn"):
            today = date.today()
            sample_data = []
            for i in range(13, -1, -1):
                d = today - pd.Timedelta(days=int(i))
                base_screen = 7.5 + (1.2 if i % 7 < 5 else -1.8) + (i % 3) * 0.3
                base_sleep = 6.8 + (i % 2) * 0.5 - (0.6 if base_screen > 8.0 else 0)
                breaks = 1 if base_screen > 8.0 else (3 if i % 2 == 0 else 2)
                symptom = int(max(2, min(12, round(base_screen * 0.8 - base_sleep * 0.4 + (3 - breaks)))))
                sample_data.append({
                    "date": d.isoformat(),
                    "screen_hours": round(float(base_screen), 1),
                    "sleep_hours": round(float(base_sleep), 1),
                    "breaks": int(breaks),
                    "symptom_score": symptom,
                })
            st.session_state["habit_entries"] = sample_data
            st.toast("Loaded 14-day sample history!", icon="✨")
            st.rerun()
    with d_btn2:
        if st.button("🗑️ Reset Diary History", use_container_width=True, key="diary_reset_btn"):
            st.session_state["habit_entries"] = []
            st.toast("Diary history cleared.", icon="🗑️")
            st.rerun()

    st.markdown("---")
    col_entry, col_charts = st.columns([1, 1.4], gap="large")

    with col_entry:
        st.markdown("#### 📝 Log Daily Habits")
        with st.form("habit_diary_entry_form"):
            entry_date = st.date_input("Entry Date", value=date.today())
            screen_hours = st.number_input("Daily Screen Time (hours)", min_value=0.0, max_value=24.0, value=6.5, step=0.5)
            sleep_hours = st.number_input("Sleep Last Night (hours)", min_value=0.0, max_value=24.0, value=7.0, step=0.5)
            breaks = st.number_input("Hourly Micro-Breaks Taken", min_value=0, max_value=20, value=2, step=1)
            track_symptoms = st.checkbox("Record Today's Symptom Score", value=True)
            symptom_score = st.slider(
                "Symptom Discomfort Total (0-15)",
                min_value=0,
                max_value=15,
                value=4,
                disabled=not track_symptoms,
            )
            submit_log = st.form_submit_button("💾 Save Daily Log", type="primary", use_container_width=True)

        if submit_log:
            new_entry = {
                "date": entry_date.isoformat(),
                "screen_hours": float(screen_hours),
                "sleep_hours": float(sleep_hours),
                "breaks": int(breaks),
                "symptom_score": int(symptom_score) if track_symptoms else None,
            }
            existing = [item for item in st.session_state["habit_entries"] if str(item.get("date")) != new_entry["date"]]
            existing.append(new_entry)
            st.session_state["habit_entries"] = sorted(existing, key=lambda x: x["date"])
            notify_activity_completed("diary")
            st.success(f"Log for {entry_date.isoformat()} saved.")
            st.rerun()

        st.markdown("#### 📂 Import Historical Diary")
        with st.form("diary_import_form"):
            uploaded = st.file_uploader("Upload previously exported CSV", type=["csv"])
            import_btn = st.form_submit_button("Import CSV", use_container_width=True)

        if import_btn and uploaded is not None:
            try:
                imported = _read_diary_upload(uploaded)
                by_date = {str(item["date"]): item for item in st.session_state["habit_entries"]}
                by_date.update({str(item["date"]): item for item in imported})
                st.session_state["habit_entries"] = sorted(by_date.values(), key=lambda x: x["date"])
                st.success(f"Imported {len(imported)} diary entries.")
                st.rerun()
            except Exception as err:
                st.error(f"Import validation error: {err}")

    with col_charts:
        st.markdown("#### 📊 Analytical Visualizations")
        entries = st.session_state["habit_entries"]
        if entries:
            trend_chart = build_trend_chart(entries)
            if trend_chart:
                st.altair_chart(trend_chart, use_container_width=True)

            corr_chart = build_symptom_correlation_chart(entries)
            if corr_chart:
                st.altair_chart(corr_chart, use_container_width=True)

            df_entries = pd.DataFrame(entries).sort_values("date")
            st.dataframe(df_entries, use_container_width=True, hide_index=True)

            st.download_button(
                "📥 Export Complete Diary CSV",
                data=df_entries.to_csv(index=False).encode("utf-8"),
                file_name="eyeguard_habit_diary.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No diary records entered yet. Log your daily habits on the left or upload a CSV.")


def _start_timer(kind: str, minutes: int) -> None:
    duration = int(minutes * 60)
    now = time.monotonic()
    st.session_state["timer_kind"] = kind
    st.session_state["timer_duration"] = duration
    st.session_state["timer_deadline"] = now + duration
    st.session_state["timer_started_at"] = now
    st.session_state["timer_paused_remaining"] = duration
    st.session_state["timer_running"] = True
    st.session_state["timer_complete"] = False


def _render_break_timer() -> None:
    st.markdown("### ⏱️ 20-20-20 Smart Break Timer")
    st.write("Structured interval pacing with optional audio chimes to remind you to rest your eyes regularly.")
    st.html(format_source_links_html(["aao_computers", "talens_2022"], dark=True))

    @st.fragment(run_every=1)
    def timer_panel() -> None:
        running = st.session_state["timer_running"]

        adaptive_enabled = st.session_state.get("adaptive_pacing", False)
        cached_assess = st.session_state.get("last_risk_assessment", {})
        raw_score = (
            float(cached_assess.get("predicted_score", 0.0))
            if isinstance(cached_assess, dict)
            else 0.0
        )
        if raw_score >= 10.0:
            suggested_focus, suggested_rest, pacing_tier = 15, 5, "Shorter Focus Intervals (High Strain Band)"
        elif raw_score >= 5.5:
            suggested_focus, suggested_rest, pacing_tier = 20, 3, "Standard 20-Minute Focus Intervals"
        else:
            suggested_focus, suggested_rest, pacing_tier = 25, 5, "Balanced Focus & Preventative Breaks"

        default_focus = suggested_focus if adaptive_enabled else 20
        default_rest = suggested_rest if adaptive_enabled else 5

        mode_col1, mode_col2 = st.columns(2)
        with mode_col1:
            adaptive_toggle = st.toggle(
                "🧠 Adaptive Pacing",
                value=adaptive_enabled,
                disabled=running,
                key="timer_adaptive_toggle",
            )
            st.session_state["adaptive_pacing"] = adaptive_toggle
        with mode_col2:
            strict_toggle = st.toggle(
                "🔒 Strict Break Interlock",
                value=st.session_state.get("strict_interlock", False),
                disabled=running,
                key="timer_strict_toggle",
            )
            st.session_state["strict_interlock"] = strict_toggle

        if adaptive_toggle:
            st.info(f"Adaptive Cadence ({pacing_tier}): {suggested_focus}m focus / {suggested_rest}m break")

        c_int1, c_int2 = st.columns(2)
        with c_int1:
            focus_minutes = st.number_input("Focus Work Duration (minutes)", min_value=1, max_value=120, value=default_focus, step=1, disabled=running)
        with c_int2:
            rest_minutes = st.number_input("Break Rest Duration (minutes)", min_value=1, max_value=30, value=default_rest, step=1, disabled=running)

        if st.button("🎧 Play Calm Audio Tone", key="timer_alpha_btn"):
            trigger_audio_chime("alpha_focus")
            st.toast("Playing calm relaxation chime...", icon="🎵")

        if running:
            remaining = max(0, int(st.session_state["timer_deadline"] - time.monotonic()))
            duration = max(1, int(st.session_state["timer_duration"]))
            progress_val = max(0.0, min(1.0, 1 - remaining / duration))
            mins, secs = divmod(remaining, 60)

            st.html(
                f"""<div class="timer-radial-card pulse-glow">
<div class="timer-mode-badge">{st.session_state['timer_kind']} INTERVAL IN PROGRESS</div>
<div class="timer-big-digits">{mins:02d}:{secs:02d}</div>
<div style="font-size: 0.88rem; color: #94A3B8; font-weight:500;">Look ~20 feet away during break pauses</div>
</div>"""
            )
            st.progress(progress_val)

            if remaining <= 0:
                st.session_state["timer_running"] = False
                st.session_state["timer_complete"] = True
                st.session_state["timer_paused_remaining"] = 0
                notify_activity_completed("timer")
                if st.session_state["audio_enabled"]:
                    trigger_audio_chime("focus_complete" if st.session_state["timer_kind"] == "Focus" else "break_complete")
                st.rerun()

            if st.session_state.get("strict_interlock", False) and st.session_state["timer_kind"] == "Break":
                st.warning("🔒 Strict Break Interlock Active: Pause/Reset disabled until break finishes.")
            else:
                btn_col1, btn_col2 = st.columns(2)
                if btn_col1.button("⏸️ Pause Timer", use_container_width=True, key="timer_pause_btn"):
                    st.session_state["timer_paused_remaining"] = remaining
                    st.session_state["timer_running"] = False
                    st.session_state["timer_complete"] = False
                    st.rerun()
                if btn_col2.button("⏹️ Reset Timer", use_container_width=True, key="timer_reset_btn"):
                    st.session_state["timer_running"] = False
                    st.session_state["timer_complete"] = False
                    st.session_state["timer_paused_remaining"] = 0
                    st.rerun()
        else:
            if st.session_state["timer_complete"]:
                st.success("🎉 Interval complete! Rest your eyes and blink comfortably.")

            if st.session_state["timer_paused_remaining"] > 0:
                rem = int(st.session_state["timer_paused_remaining"])
                st.html(
                    f"""<div class="timer-radial-card" style="border-color: rgba(245, 158, 11, 0.5);">
<div class="timer-mode-badge" style="background:rgba(245,158,11,0.2); border-color:#F59E0B; color:#FBBF24;">TIMER PAUSED</div>
<div class="timer-big-digits" style="color: #FBBF24;">{rem // 60:02d}:{rem % 60:02d}</div>
</div>"""
                )
                r_col1, r_col2 = st.columns(2)
                if r_col1.button("▶️ Resume Timer", type="primary", use_container_width=True, key="timer_resume_btn"):
                    st.session_state["timer_deadline"] = time.monotonic() + rem
                    st.session_state["timer_running"] = True
                    st.session_state["timer_complete"] = False
                    st.rerun()
                if r_col2.button("⏹️ Reset", use_container_width=True, key="timer_reset_paused_btn"):
                    st.session_state["timer_paused_remaining"] = 0
                    st.session_state["timer_complete"] = False
                    st.rerun()
            else:
                st.html(
                    f"""<div class="timer-radial-card">
<div class="timer-mode-badge" style="background:rgba(255,255,255,0.06); border-color:rgba(255,255,255,0.15); color:#94A3B8;">STANDBY READY</div>
<div class="timer-big-digits" style="color: #64748B; text-shadow:none;">{int(focus_minutes):02d}:00</div>
<div style="font-size: 0.84rem; color: #64748B;">Select duration and launch session below</div>
</div>"""
                )
                s_col1, s_col2 = st.columns(2)
                if s_col1.button("🚀 Start Focus Work Session", type="primary", use_container_width=True, key="timer_start_focus"):
                    _start_timer("Focus", int(focus_minutes))
                    st.rerun()
                if s_col2.button("☕ Start Micro-Break Interval", use_container_width=True, key="timer_start_break"):
                    _start_timer("Break", int(rest_minutes))
                    st.rerun()

    timer_panel()

    st.markdown("---")
    if st.button("✨ Complete 20-Second Guided Optical Reset", type="primary", use_container_width=True, key="timer_quick_reset_btn"):
        notify_activity_completed("timer")
        st.rerun()


def _render_eye_exercises() -> None:
    st.markdown("### 🧘 Eye Relaxation Studio & Vision Gym")
    st.write("Gentle break routines to step away from fixed close-up screen focus. Stop immediately if any movement feels uncomfortable.")
    st.caption(f"⚕️ **{MEDICAL_DISCLAIMER}**")

    exercise_titles = [f"{ex['icon']} {ex['title']} ({ex['duration_seconds']}s)" for ex in EYE_EXERCISES]
    selected_idx = st.selectbox(
        "Choose a Break Routine",
        range(len(EYE_EXERCISES)),
        format_func=lambda i: exercise_titles[i],
        index=0,
        key="vision_gym_select",
    )
    current_ex = EYE_EXERCISES[selected_idx]
    grade_meta = get_grade_meta(current_ex.get("grade", "Traditional only"))

    player_col1, player_col2 = st.columns([1.4, 1], gap="large")
    with player_col1:
        if current_ex["id"] == "figure_eight":
            st.html(render_figure_eight_animation())
        elif current_ex["id"] == "blink_squeeze":
            st.html(render_blink_squeeze_animation())
        elif current_ex["id"] == "near_far":
            st.info("Shift focus smoothly between a nearby object and a distant view (~20+ feet away) while blinking freely.")
        elif current_ex["id"] == "palming":
            st.info("Warm clean hands and cup lightly over closed eyelids — never press on the eyeballs. (Traditional only)")
        elif current_ex["id"] == "orbital_compass":
            st.info("Look gently in comfortable directions away from your monitor, blinking naturally. (Traditional only)")

        if st.button(f"✅ Mark '{current_ex['title']}' Completed", type="primary", use_container_width=True, key="vision_gym_complete_btn"):
            st.session_state["exercises_completed_today"] = st.session_state.get("exercises_completed_today", 0) + 1
            notify_activity_completed("exercise")
            if st.session_state.get("audio_enabled", True):
                trigger_audio_chime("focus_complete")
            st.success("🎉 Break routine completed!")

    with player_col2:
        st.html(
            f"""<div class="clinical-card" style="border-left: 4px solid {grade_meta['color']} !important; height:100%;">
<div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
<span style="font-size: 0.72rem; font-weight: 800; text-transform: uppercase; color: #06B6D4;">{current_ex['category']} &bull; {current_ex['duration_seconds']}s</span>
<span style="font-size: 0.72rem; font-weight: 700; color: {grade_meta['color']}; background:{grade_meta['bg_dark']}; border:1px solid {grade_meta['color']}; padding:2px 7px; border-radius:4px;">{grade_meta['label']}</span>
</div>
<div style="font-weight: 800; font-size: 1.15rem; color: #F8FAFC; margin: 6px 0;">{current_ex['icon']} {current_ex['title']}</div>
<div style="font-size: 0.86rem; color: #CBD5E1; line-height: 1.55; margin-bottom: 10px;">{current_ex['summary']}</div>
<div style="background: rgba(6, 182, 212, 0.1); border: 1px solid rgba(6, 182, 212, 0.25); border-radius: 8px; padding: 10px 12px; margin-bottom: 12px; font-size: 0.82rem; color: #38BDF8;">
<strong>Evidence Note:</strong> {current_ex['clinical_benefit']}
</div>
<ol style="padding-left: 18px; margin: 0; font-size: 0.84rem; color: #CBD5E1; line-height: 1.65;">
{"".join(f"<li>{s}</li>" for s in current_ex['steps'])}
</ol>
</div>"""
        )


def _render_care_guide() -> None:
    st.markdown("### 💡 Screen-Care Guide & Remedies")
    st.warning(f"⚕️ **{MEDICAL_DISCLAIMER}** Every care tip and remedy below displays its evidence grade and source.")

    # Ergonomic Readiness Self-Check
    st.markdown("#### 📐 Workstation Ergonomic Self-Check")
    ec1, ec2 = st.columns(2)
    with ec1:
        e1 = st.checkbox("Display positioned roughly arm's length away", value=True, key="ergo_e1")
        e2 = st.checkbox("Top of monitor positioned at or slightly below eye level", value=True, key="ergo_e2")
        e3 = st.checkbox("Display angled to minimize window/overhead glare", value=False, key="ergo_e3")
    with ec2:
        e4 = st.checkbox("Screen brightness matched comfortably to room lighting", value=True, key="ergo_e4")
        e5 = st.checkbox("Direct fan / AC air drafts kept away from eyes", value=True, key="ergo_e5")
        e6 = st.checkbox("Text size enlarged enough to read comfortably without leaning in", value=True, key="ergo_e6")

    passed = sum([e1, e2, e3, e4, e5, e6])
    score_pct = int((passed / 6) * 100)
    badge_color = "#10B981" if score_pct >= 80 else ("#F59E0B" if score_pct >= 60 else "#EF4444")
    st.html(
        f"""<div class="clinical-card" style="display:flex; justify-content:space-between; align-items:center; margin:10px 0 18px 0; border-left: 4px solid {badge_color} !important;">
<div>
<div style="font-weight:700; font-size:1.05rem; color:#F8FAFC;">Workstation Comfort Check</div>
<div style="font-size:0.84rem; color:#94A3B8;">{passed} of 6 practical checks selected (AAO / NHS guidance)</div>
</div>
<div style="font-family:'JetBrains Mono', monospace; font-size:1.8rem; font-weight:800; color:{badge_color};">{score_pct}%</div>
</div>"""
    )

    # Care tips with individual source links
    tip_cols = st.columns(len(CARE_TIP_SECTIONS))
    for idx, section in enumerate(CARE_TIP_SECTIONS):
        with tip_cols[idx]:
            st.markdown(f"#### {section['title']}")
            for tip in section["tips"]:
                meta = get_grade_meta(tip["grade"])
                src_html = format_source_links_html(tip.get("source_ids", []), dark=True)
                st.html(
                    f"""<div class="clinical-card" style="border-left: 3px solid {meta['color']} !important; padding: 12px 14px !important; margin-bottom: 10px !important;">
<div style="font-size:0.7rem; font-weight:800; color:{meta['color']}; text-transform:uppercase; margin-bottom:4px;">{meta['label']}</div>
<div style="font-size:0.84rem; color:#E2E8F0; line-height:1.5; margin-bottom:6px;">{tip['text']}</div>
<div>{src_html}</div>
</div>"""
                )

    st.markdown("---")

    # Ayurvedic & Traditional Remedies Section (Change 2)
    st.markdown(f"### {_get_lang_text('remedies_header')}")
    st.info(f"⚕️ **{MEDICAL_DISCLAIMER}**")
    _render_evidence_legend(dark=True)

    rem_cols = st.columns(2, gap="medium")
    for idx, rem in enumerate(AYURVEDIC_REMEDIES):
        with rem_cols[idx % 2]:
            meta = get_grade_meta(rem["grade"])
            steps_html = "".join(f"<li>{s}</li>" for s in rem["steps"])
            src_html = format_source_links_html(rem.get("source_ids", []), dark=True)
            st.html(
                f"""<div class="clinical-card" style="border-left: 4px solid {meta['color']} !important; margin-bottom: 14px !important;">
<div style="display:flex; gap:14px; align-items:flex-start; flex-wrap:wrap;">
    <div style="flex-shrink:0;">{rem['svg_illustration']}</div>
    <div style="flex:1; min-width:210px;">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px;">
            <strong style="color:#F8FAFC; font-size:1.0rem;">{rem['name']}</strong>
            <span style="font-size:0.72rem; font-weight:800; color:{meta['color']}; background:{meta['bg_dark']}; border:1px solid {meta['color']}; padding:2px 8px; border-radius:4px;">{meta['label']}</span>
        </div>
        <div style="font-size:0.78rem; color:#94A3B8; margin-bottom:6px;"><strong>Tradition:</strong> {rem['tradition']}</div>
    </div>
</div>
<div style="font-size:0.84rem; color:#E2E8F0; margin:8px 0 6px 0;"><strong>What it is:</strong> {rem['what_it_is']}</div>
<div style="font-size:0.82rem; color:#CBD5E1; margin-bottom:8px;">
    <strong>Step-by-step how to:</strong>
    <ol style="margin:4px 0 0 18px; padding:0; line-height:1.5;">{steps_html}</ol>
</div>
<div style="font-size:0.8rem; color:#FECACA; background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.32); border-radius:6px; padding:8px 10px; margin-bottom:8px;">
    <strong>Safety note:</strong> {rem['safety_note']}
</div>
<div style="font-size:0.8rem; color:#CBD5E1; margin-bottom:8px;">
    <strong>Evidence note:</strong> {rem['evidence_note']}
</div>
<div>{src_html}</div>
</div>"""
            )


def _render_find_a_doctor() -> None:
    st.markdown(f"### {_get_lang_text('doctor_header')}")
    st.warning(f"⚕️ **{MEDICAL_DISCLAIMER}**")
    st.write(
        "Locate an eye-care professional near you in India. No health answers, survey inputs, or "
        "personal details are attached to the link — only the selected city and speciality."
    )

    col_city, col_spec = st.columns([1.1, 1], gap="large")
    with col_city:
        selected_city = st.selectbox(
            "Select City (India)",
            options=INDIAN_CITIES,
            index=0,
            key="doctor_city_select",
        )
        custom_city = st.text_input(
            "Or type another city name (overrides dropdown if filled)",
            value="",
            placeholder="e.g., Kochi, Surat, Nagpur",
            key="doctor_custom_city",
        )

    with col_spec:
        speciality_choice = st.radio(
            "Speciality",
            options=list(DOCTOR_SPECIALITIES.keys()),
            index=0,
            key="doctor_speciality_radio",
        )

    effective_city = custom_city.strip() if custom_city.strip() else selected_city
    practo_url = build_practo_url(effective_city, speciality_choice)
    maps_url = "https://www.google.com/maps/search/eye+doctor+near+me"

    st.caption(f"Target link (contains city & speciality only): `{practo_url}`")

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        st.link_button(
            "🔎 Open Practo in New Tab",
            url=practo_url,
            type="primary",
            use_container_width=True,
        )
    with btn_col2:
        st.link_button(
            "🗺️ Backup: Google Maps 'eye doctor near me'",
            url=maps_url,
            use_container_width=True,
        )

    st.caption("Opens Practo (India only). AsthenoZero is not affiliated with Practo.")

    st.markdown("---")
    st.html(
        f"""<div class="urgent-banner-glow">
<div style="font-weight: 800; font-size: 1.05rem; margin-bottom: 6px; color:#FCA5A5;">
🚨 See a doctor urgently if you experience:
</div>
<ul style="margin: 6px 0 0 18px; padding: 0; font-size: 0.9rem; line-height: 1.7; color:#FECACA;">
{"".join(f"<li>{item}</li>" for item in URGENT_GUIDANCE)}
</ul>
</div>"""
    )


def _render_references(model_status: dict) -> None:
    st.markdown(f"### {_get_lang_text('refs_header')}")
    st.write(
        "Every health tip, nutrition note, and remedy on AsthenoZero maps strictly to the verified sources "
        "below or is explicitly labeled Traditional only / General health."
    )

    _render_evidence_legend(dark=True)

    for idx, src in enumerate(VERIFIED_SOURCE_LIST, start=1):
        st.html(
            f"""<div class="clinical-card" style="border-left: 4px solid #38BDF8 !important; margin-bottom: 10px !important;">
<div style="font-weight:700; font-size:0.95rem; color:#F8FAFC; margin-bottom:4px;">{idx}. {src['citation']}</div>
<div style="font-size:0.85rem; color:#CBD5E1; line-height:1.55; margin-bottom:6px;">
    <strong style="color:#34D399;">What it found:</strong> {src['what_it_found']}
</div>
<div><a href="{src['url']}" target="_blank" rel="noopener noreferrer" style="color:#38BDF8; font-size:0.82rem; font-weight:600;">{src['url']} &nearr;</a></div>
</div>"""
        )

    st.markdown("---")
    st.markdown("#### 🤖 Model Transparency & Live Cohort Metadata")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Model Version", f"v{model_status['version']}")
    m2.metric("Training Rows", f"N = {model_status['training_rows']}")
    m3.metric("Last Retrain", model_status["last_retrain_date"])
    m4.metric("Last Gate Result", model_status["gate_result"])


def main() -> None:
    st.set_page_config(
        page_title="AsthenoZero | Precision Ophthalmic Suite",
        page_icon="👁️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _ensure_session_state()
    _run_startup_retrain_once()

    model_status = get_model_status_summary()

    st.html(get_clinical_theme_css())
    _render_sidebar(model_status)
    _render_hero_banner(model_status)
    render_strict_rehab_alert()

    if st.session_state.get("_startup_retrain_notice"):
        st.info(st.session_state.pop("_startup_retrain_notice"))

    tabs = st.tabs(
        [
            "📊 Clinical Risk Assessment",
            "👁️ Live Blink Diagnostic",
            "📈 Habit Diary & Analytics",
            "⏱️ 20-20-20 Smart Timer",
            "🧘 Eye Relaxation & Vision Gym",
            "💡 Care Guide & Remedies",
            "🩺 Find a Doctor",
            "📚 References",
        ]
    )

    with tabs[0]:
        _render_survey_estimate(model_status)
    with tabs[1]:
        _render_blink_test()
    with tabs[2]:
        _render_habit_diary()
    with tabs[3]:
        _render_break_timer()
    with tabs[4]:
        _render_eye_exercises()
    with tabs[5]:
        _render_care_guide()
    with tabs[6]:
        _render_find_a_doctor()
    with tabs[7]:
        _render_references(model_status)


if __name__ == "__main__":
    main()
