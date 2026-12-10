"""Personalized recommendation engine backed strictly by verified clinical sources."""

from __future__ import annotations

from typing import Any

from eyeguard.evidence import VERIFIED_SOURCES


def _cite(source_ids: list[str]) -> str:
    labels = [
        VERIFIED_SOURCES[sid]["short_label"]
        for sid in source_ids
        if sid in VERIFIED_SOURCES
    ]
    return " | ".join(labels)


def analyze_risk_factors(
    age_group: str,
    screen_time: str,
    sleep: str,
    breaks: str,
    device: str,
    vision_correction: str,
    estimated_score: float,
    nightlight_mode: str = "No",
) -> dict[str, Any]:
    """Analyze contributory habit indicators and generate source-backed recommendations."""
    del age_group  # retained in signature for backward compatibility
    risk_drivers: list[dict[str, str]] = []
    protective_factors: list[dict[str, str]] = []
    clinical_recommendations: list[dict[str, Any]] = []

    # 1. Screen Time Analysis
    if screen_time in ["6-8 hours", "More than 8 hours"]:
        risk_drivers.append({
            "factor": "High Daily Screen Exposure",
            "impact": "High",
            "detail": (
                f"Reporting {screen_time} of daily display use is associated with increased near-focus "
                "effort and reduced spontaneous blinking."
            ),
        })
        src_ids = ["aao_computers", "sheppard_2018"]
        clinical_recommendations.append({
            "category": "Workstation Ergonomics",
            "priority": "High",
            "title": "Optimize Display Distance, Height & Glare Control",
            "action": (
                "Sit roughly arm's length from your screen with the monitor positioned so your gaze angles "
                "slightly downward. Match screen brightness to room lighting and reduce window or overhead glare."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })
    elif screen_time in ["Less than 2 hours", "2-4 hours"]:
        protective_factors.append({
            "factor": "Moderate Daily Screen Hours",
            "detail": f"{screen_time} keeps cumulative daily near-work visual load lower.",
        })

    # 2. Break Frequency Analysis
    if breaks in ["0", "1-2"]:
        risk_drivers.append({
            "factor": "Infrequent Visual Breaks",
            "impact": "High",
            "detail": (
                f"Taking {breaks} short breaks per hour limits opportunities for your eyes to relax "
                "from continuous near-point focus."
            ),
        })
        src_ids = ["aao_computers", "talens_2022"]
        clinical_recommendations.append({
            "category": "20-20-20 Micro-Break Habit",
            "priority": "High",
            "title": "Schedule Regular 20-20-20 Visual Pauses",
            "action": (
                "Follow the 20-20-20 rule recommended by ophthalmic guidelines: every 20 minutes, look at "
                "an object about 20 feet away for at least 20 seconds."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })
    elif breaks in ["4-5", "5 or more"]:
        protective_factors.append({
            "factor": "Frequent Micro-Breaks",
            "detail": f"Taking {breaks} breaks per hour gives regular relief from continuous near focus.",
        })

    # 3. Sleep Duration & Nightlight Note
    if sleep in ["Less than 5 hours", "5-6 hours"]:
        risk_drivers.append({
            "factor": "Shorter Sleep Duration",
            "impact": "Moderate",
            "detail": f"Sleeping {sleep} per night was associated with higher fatigue scores in the exploratory cohort.",
        })
        src_ids = ["schollhorn_2023", "aao_computers"]
        clinical_recommendations.append({
            "category": "Evening Screen & Sleep Hygiene",
            "priority": "Moderate",
            "title": "Limit Bright Evening Screens Before Bedtime",
            "action": (
                "Consider stepping away from bright displays before sleep. Controlled lab research links lower "
                "evening melanopic screen light to easier sleep onset, though night-mode settings have not been "
                "proven to reduce eye strain."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })
    elif sleep in ["7-8 hours", "More than 8 hours"]:
        protective_factors.append({
            "factor": "Adequate Nightly Sleep",
            "detail": f"Getting {sleep} supports overall rest and daytime visual comfort.",
        })

    if nightlight_mode == "Yes":
        protective_factors.append({
            "factor": "Evening Nightlight Logged (Not an Eye-Strain Cure)",
            "detail": (
                "Nightlight preference recorded. One lab study (Schollhorn et al., 2023) linked lower melanopic "
                "evening light to easier sleep onset, but phone night-mode settings are not proven to reduce eye strain."
            ),
        })

    # 4. Device Type Analysis
    if device in ["Phone", "Tab"]:
        risk_drivers.append({
            "factor": "Handheld Small-Screen Viewing",
            "impact": "Moderate",
            "detail": f"Frequent use of {device} often encourages closer viewing distances and smaller text reading.",
        })
        src_ids = ["sheppard_2018", "aao_computers"]
        clinical_recommendations.append({
            "category": "Handheld Viewing Comfort",
            "priority": "Moderate",
            "title": "Increase Text Size & Avoid Crowding the Screen",
            "action": (
                "Enlarge on-screen text and zoom comfortably so you do not hold handheld devices close to your face, "
                "and adjust brightness to match room lighting."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })

    # 5. Vision Correction & Blue-Light Glasses Analysis
    if vision_correction == "Yes":
        src_ids = ["aao_computers", "sheppard_2018"]
        clinical_recommendations.append({
            "category": "Refractive & Lens Check",
            "priority": "Moderate",
            "title": "Ensure Prescription Matches Screen Distance",
            "action": (
                "If your eyes still ache or blur at desk distance, ask an optometrist or ophthalmologist whether "
                "your current glasses or contact lens prescription fits typical intermediate monitor distances."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })
    elif vision_correction == "Blue-light / computer glasses (no power)":
        src_ids = ["cochrane_2023", "aao_computers"]
        clinical_recommendations.append({
            "category": "Blue-Light Filtering Lenses",
            "priority": "Routine",
            "title": "Understand Evidence on Non-Prescription Blue-Light Glasses",
            "action": (
                "A 2023 Cochrane systematic review found that blue-light filtering spectacle lenses may make little "
                "or no difference to short-term eye strain compared with standard lenses. Prioritize ergonomic breaks, "
                "blinking, and an optometry exam if symptoms persist."
            ),
            "evidence": _cite(src_ids),
            "source_ids": src_ids,
        })
    else:
        if estimated_score > 7.0:
            risk_drivers.append({
                "factor": "Higher Symptom Score Without Prescription Lenses",
                "impact": "Moderate",
                "detail": "Frequent visual fatigue without corrective lenses may warrant checking for mild uncorrected refractive error.",
            })
            src_ids = ["sheppard_2018", "aao_computers"]
            clinical_recommendations.append({
                "category": "Professional Screening",
                "priority": "High",
                "title": "Schedule a Routine Comprehensive Eye Exam",
                "action": (
                    "Even mild uncorrected refractive error (such as low astigmatism) can add effort during prolonged "
                    "reading. An optometrist or ophthalmologist can check whether prescription lenses are helpful."
                ),
                "evidence": _cite(src_ids),
                "source_ids": src_ids,
            })

    # Universal Ocular Surface Recommendation
    surface_sources = ["sheppard_2018", "tfos_dews2_2017", "nhs_dry_eyes"]
    clinical_recommendations.append({
        "category": "Ocular Surface & Blinking",
        "priority": "High" if estimated_score > 6.0 else "Routine",
        "title": "Maintain Full, Natural Blinking & Safe Tear Care",
        "action": (
            "Concentrated screen viewing reduces natural blinking and complete eyelid closure, leaving the tear film "
            "more prone to evaporation. Remember to blink fully during screen tasks, avoid air blowing in your face, "
            "and use sterile pharmacy artificial tears if advised by a clinician."
        ),
        "evidence": _cite(surface_sources),
        "source_ids": surface_sources,
    })

    # Exploratory score categorization
    if estimated_score <= 4.0:
        severity = "Low Risk"
        badge_class = "status-low"
        summary_text = "Exploratory habit score falls in the lower strain band. Continue steady breaks and comfortable lighting."
    elif estimated_score <= 8.0:
        severity = "Mild Discomfort"
        badge_class = "status-mild"
        summary_text = "Exploratory habit score falls in the mild discomfort band. Regular breaks, glare control, and blinking can help."
    elif estimated_score <= 11.0:
        severity = "Moderate Strain"
        badge_class = "status-moderate"
        summary_text = "Exploratory habit score falls in the moderate strain band. Consider ergonomic changes and an eye-care checkup."
    else:
        severity = "High Digital Strain"
        badge_class = "status-high"
        summary_text = "Exploratory habit score falls in the higher strain band. Consider a professional eye exam and workstation adjustments."

    return {
        "severity": severity,
        "badge_class": badge_class,
        "estimated_score": estimated_score,
        "summary_text": summary_text,
        "risk_drivers": risk_drivers,
        "protective_factors": protective_factors,
        "clinical_recommendations": clinical_recommendations,
    }
