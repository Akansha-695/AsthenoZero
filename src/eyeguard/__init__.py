"""AsthenoZero clinical, gamification, evidence, retraining, and analytical modules."""

from eyeguard.analytics import (
    build_symptom_correlation_chart,
    build_trend_chart,
    calculate_diary_kpis,
    get_cohort_comparison,
)
from eyeguard.blink_monitor import BlinkMonitor
from eyeguard.care_content import CARE_SECTIONS, CARE_SOURCES, CARE_TIP_SECTIONS, URGENT_GUIDANCE
from eyeguard.clinical_pathology import (
    calculate_divergence_index,
    get_ophthalmic_dietary_protocol,
    get_vulnerable_conditions,
    simulate_5year_ocular_projection,
)
from eyeguard.evidence import (
    AYURVEDIC_REMEDIES,
    EVIDENCE_GRADES,
    MEDICAL_DISCLAIMER,
    VERIFIED_SOURCES,
    VERIFIED_SOURCE_LIST,
)
from eyeguard.eye_exercises import (
    EYE_EXERCISES,
    render_blink_squeeze_animation,
    render_figure_eight_animation,
)
from eyeguard.gamification import (
    award_coins,
    break_streak_simulation,
    buy_shield,
    ensure_gamification_state,
    notify_activity_completed,
    render_gamification_sidebar,
    render_strict_rehab_alert,
    render_top_navbar_badges,
    repair_streak_with_coins,
    spend_coins,
)
from eyeguard.recommendations import analyze_risk_factors
from eyeguard.report_generator import generate_clinical_html_report
from eyeguard.retrain import get_model_status_summary, maybe_retrain_model
from eyeguard.sound_alerts import trigger_audio_chime
from eyeguard.storage import append_submission, detect_storage_backend, load_submissions
from eyeguard.theme import get_clinical_theme_css, render_risk_gauge_svg

__all__ = [
    "AYURVEDIC_REMEDIES",
    "BlinkMonitor",
    "CARE_SECTIONS",
    "CARE_SOURCES",
    "CARE_TIP_SECTIONS",
    "EVIDENCE_GRADES",
    "EYE_EXERCISES",
    "MEDICAL_DISCLAIMER",
    "URGENT_GUIDANCE",
    "VERIFIED_SOURCES",
    "VERIFIED_SOURCE_LIST",
    "analyze_risk_factors",
    "append_submission",
    "award_coins",
    "break_streak_simulation",
    "build_symptom_correlation_chart",
    "build_trend_chart",
    "buy_shield",
    "calculate_diary_kpis",
    "calculate_divergence_index",
    "detect_storage_backend",
    "ensure_gamification_state",
    "generate_clinical_html_report",
    "get_clinical_theme_css",
    "get_cohort_comparison",
    "get_model_status_summary",
    "get_ophthalmic_dietary_protocol",
    "get_vulnerable_conditions",
    "load_submissions",
    "maybe_retrain_model",
    "notify_activity_completed",
    "render_blink_squeeze_animation",
    "render_figure_eight_animation",
    "render_gamification_sidebar",
    "render_risk_gauge_svg",
    "render_strict_rehab_alert",
    "render_top_navbar_badges",
    "repair_streak_with_coins",
    "simulate_5year_ocular_projection",
    "spend_coins",
    "trigger_audio_chime",
]
