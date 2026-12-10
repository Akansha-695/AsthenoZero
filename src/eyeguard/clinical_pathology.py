"""AsthenoZero — Ocular Habit Indicators, Nutritional Evidence & Divergence Check.

All health and dietary notes here adhere strictly to verified sources in eyeguard.evidence.
Unsupported numeric claims, unverified doses, and unproven projections have been removed.
"""

from __future__ import annotations

from typing import Any


def get_vulnerable_conditions(habit_dict: dict[str, Any], score: float) -> list[dict[str, Any]]:
    """Evaluate habit inputs to identify general eye-comfort areas (tiers only, not probabilities)."""
    screen_time = str(habit_dict.get("screen_time_category", ""))
    sleep = str(habit_dict.get("sleep_category", ""))
    breaks = str(habit_dict.get("breaks_per_hour_category", ""))
    device = str(habit_dict.get("primary_device", ""))
    vision_corr = str(habit_dict.get("vision_correction", ""))
    wears_contacts = habit_dict.get("wears_contact_lenses")

    conditions: list[dict[str, Any]] = []

    # 1. Dry Eye & Evaporative Tear Film Stress (MGD context)
    if screen_time in ["6-8 hours", "More than 8 hours"] or breaks in ["0", "1-2"] or score >= 6.5:
        tier = "High" if (screen_time == "More than 8 hours" or score >= 9.0) else "Moderate"
        conditions.append({
            "name": "Evaporative Dry Eye & Eyelid Oil Gland Stress",
            "icon": "💧",
            "severity": f"{tier} Tier",
            "risk_tier": tier,
            "badge_color": "#EF4444" if tier == "High" else "#F59E0B",
            "short_summary": "Reduced or incomplete blinking during screen use allows tears to evaporate more quickly.",
            "visual_tags": ["Reduced Blinking", "Tear Evaporation", "Screen Exposure"],
            "rx_short": "Practice full blinks + warm (not hot) clean compresses (5–10 min)",
            "etiology": (
                "Concentrated digital viewing reduces spontaneous blink rate and complete eyelid closure. "
                "Without full blinks, eyelid oils spread less evenly across the tear film and ocular surface dryness can increase."
            ),
            "hallmark_symptoms": [
                "Dry, gritty, or burning eye sensation",
                "Intermittent watering or irritation in dry air-conditioned rooms",
                "Temporary blur that clears briefly after blinking",
            ],
            "prevention": "Take regular visual breaks, apply a warm clean cloth compress (5–10 min), and ask a doctor about sterile lubricating drops if persistent.",
            "source_ids": ["sheppard_2018", "tfos_dews2_2017", "nhs_dry_eyes"],
            "tier_note": "Habit-based tier indicator — not a medical probability or diagnosis.",
        })

    # 2. Focusing Fatigue / Near-Work Strain
    if breaks in ["0", "1-2"] or screen_time in ["6-8 hours", "More than 8 hours"] or device in ["Phone", "Tab"]:
        tier = "High" if (breaks == "0" or score >= 8.0) else "Moderate"
        conditions.append({
            "name": "Near-Work Focusing Fatigue (Digital Asthenopia)",
            "icon": "🎯",
            "severity": f"{tier} Tier",
            "risk_tier": tier,
            "badge_color": "#EF4444" if tier == "High" else "#F59E0B",
            "short_summary": "Long uninterrupted near focus without distance breaks increases focusing effort and brow tension.",
            "visual_tags": ["Continuous Near Focus", "Distance Refocus Lag", "Visual Fatigue"],
            "rx_short": "20-20-20 breaks (look ~20 ft away for 20 sec every 20 min)",
            "etiology": (
                "Sustained close-up viewing keeps the eye's focusing and convergence systems continuously engaged. "
                "Without intermittent distance breaks, users frequently report tired eyes, headaches, and transient distance blur."
            ),
            "hallmark_symptoms": [
                "Tired or aching eyes after continuous screen tasks",
                "Temporary blur when shifting gaze from screen to distant objects",
                "Headache or brow discomfort after prolonged reading",
            ],
            "prevention": "Follow regular 20-20-20 visual breaks and keep screens at a comfortable arm's-length distance.",
            "source_ids": ["aao_computers", "sheppard_2018", "talens_2022"],
            "tier_note": "Habit-based tier indicator — not a medical probability or diagnosis.",
        })

    # 3. Contact Lens Care Caution (shown only to contact lens wearers, or clearly framed if legacy caller)
    show_contact_card = (
        bool(wears_contacts)
        if wears_contacts is not None
        else (vision_corr == "Yes")
    )
    if show_contact_card and (screen_time in ["4-6 hours", "6-8 hours", "More than 8 hours"] or score >= 7.0 or wears_contacts):
        conditions.append({
            "name": "If You Wear Contact Lenses: Dryness & Lens Hygiene Caution",
            "icon": "🔍",
            "severity": "Moderate Tier",
            "risk_tier": "Moderate",
            "badge_color": "#F59E0B",
            "short_summary": "Screen dryness can worsen lens discomfort; red or painful eyes while wearing lenses require urgent care.",
            "visual_tags": ["Contact Lens Wear", "Sterile Care Required", "Monitor Redness"],
            "rx_short": "Switch to glasses during discomfort; seek prompt care for a painful red eye",
            "etiology": (
                "Reduced blinking during screen use can make contact lenses feel dry or uncomfortable. "
                "Improper rinsing or wearing lenses when eyes are irritated increases risk of infection."
            ),
            "hallmark_symptoms": [
                "Contact lenses feeling dry or uncomfortable during long screen days",
                "Redness or irritation (remove lenses promptly and consult a clinician if painful)",
            ],
            "prevention": "Follow your eye-care practitioner's lens schedule, never use tap or unsterile water on lenses, and seek urgent care for any painful red eye.",
            "source_ids": ["nhs_dry_eyes", "fda_eyedrops"],
            "tier_note": "Applicable only if you wear contact lenses; not a medical probability or diagnosis.",
        })

    # 4. Evening Light & Sleep Hygiene
    if sleep in ["Less than 5 hours", "5-6 hours"] or (score >= 6.0 and screen_time in ["6-8 hours", "More than 8 hours"]):
        conditions.append({
            "name": "Short Sleep & Evening Display Light Exposure",
            "icon": "🌙",
            "severity": "Moderate Tier",
            "risk_tier": "Moderate",
            "badge_color": "#8B5CF6",
            "short_summary": "Short sleep tracks with higher fatigue; bright evening screens can delay sleep onset.",
            "visual_tags": ["Short Sleep", "Evening Light", "Sleep Onset"],
            "rx_short": "Wind down screens before bedtime and prioritize regular sleep",
            "etiology": (
                "Shorter nightly sleep correlates with higher self-reported visual fatigue in survey cohorts. "
                "A controlled lab study (Schollhorn et al., 2023) linked lower evening melanopic screen light to easier sleep onset, "
                "though phone night-mode settings are not proven to reduce eye strain."
            ),
            "hallmark_symptoms": [
                "Heavy or tired eyes at the start of the day",
                "Worsening concentration and discomfort late at night",
            ],
            "prevention": "Protect 7–8 hours of nightly sleep and dim or step away from bright screens prior to bedtime.",
            "source_ids": ["schollhorn_2023"],
            "tier_note": "Habit-based tier indicator — not a medical probability or diagnosis.",
        })

    # 5. Handheld Display Viewing Comfort
    if device in ["Phone", "Tab"]:
        conditions.append({
            "name": "Handheld Device Proximity & Visual Fatigue",
            "icon": "📱",
            "severity": "Moderate Tier",
            "risk_tier": "Moderate",
            "badge_color": "#06B6D4",
            "short_summary": "Small screens held closely increase focusing and convergence effort compared with larger monitors.",
            "visual_tags": ["Close Viewing", "Small Text", "Handheld Use"],
            "rx_short": "Enlarge text size and hold handheld screens comfortably farther away",
            "etiology": (
                "Phones and tablets are often read closer to the eyes and with smaller typography, increasing demand on "
                "focusing and inward eye alignment."
            ),
            "hallmark_symptoms": [
                "Squinting or leaning closely toward small text",
                "Eyestrain after sustained mobile scrolling or reading",
            ],
            "prevention": "Increase system text size, take regular breaks, and use larger displays for long reading tasks when available.",
            "source_ids": ["sheppard_2018", "aao_computers"],
            "tier_note": "Habit-based tier indicator — not a medical probability or diagnosis.",
        })

    if not conditions:
        conditions.append({
            "name": "Low Habit Strain Profile",
            "icon": "🛡️",
            "severity": "Low Tier",
            "risk_tier": "Low",
            "badge_color": "#10B981",
            "short_summary": "Reported screen time, breaks, and sleep sit in lower-strain ranges.",
            "visual_tags": ["Balanced Habits", "Regular Breaks", "Rested"],
            "rx_short": "Continue periodic breaks, good lighting, and routine eye exams",
            "etiology": (
                "Moderate screen hours, regular micro-breaks, and adequate sleep are associated with lower self-reported eye discomfort."
            ),
            "hallmark_symptoms": [
                "Comfortable reading without frequent dryness or aching",
            ],
            "prevention": "Maintain comfortable workstation geometry, natural blinking, and routine eye checkups.",
            "source_ids": ["aao_computers", "nhs_dry_eyes"],
            "tier_note": "Habit-based tier indicator — not a medical probability or diagnosis.",
        })

    return conditions


def get_ophthalmic_dietary_protocol(habit_dict: dict[str, Any], score: float) -> list[dict[str, Any]]:
    """Return evidence-graded nutrition and general-health notes (no unverified doses or claims)."""
    del habit_dict, score

    return [
        {
            "nutrient": "Omega-3 Fatty Acids (Fish & Plant Sources)",
            "icon": "🐟",
            "grade": "Mixed",
            "dosage": "Include in balanced meals; ask a doctor before taking supplements",
            "benefit": "Mixed clinical evidence — DREAM trial found supplements no better than placebo for dry eye",
            "benefit_icon": "⚖️",
            "food_chips": ["🐟 Salmon", "🐟 Sardines", "🌱 Chia Seeds", "🥑 Flaxseed", "🥜 Walnuts"],
            "food_sources": "Fatty fish (salmon, sardines, mackerel), chia seeds, flaxseed, walnuts",
            "clinical_mechanism": (
                "Evidence is mixed. The large NIH-funded DREAM randomized trial (N Engl J Med 2018) found that "
                "omega-3 fish oil supplements performed no better than placebo for moderate-to-severe dry eye symptoms. "
                "Ask a doctor before starting any supplement."
            ),
            "priority": "Grade: Mixed",
            "source_ids": ["dream_2018", "tfos_dews2_2017"],
        },
        {
            "nutrient": "Lutein & Zeaxanthin (Leafy Greens & Colorful Foods)",
            "icon": "🥬",
            "grade": "Limited",
            "dosage": "Dietary leafy greens; ask a doctor before taking supplements",
            "benefit": "2025 high-screen-user trial found no statistically significant eye-strain benefit vs. placebo",
            "benefit_icon": "🔎",
            "food_chips": ["🥬 Spinach", "🥬 Kale", "🥚 Egg Yolks", "🫑 Bell Peppers", "🥜 Pistachios"],
            "food_sources": "Spinach, kale, collard greens, egg yolks, orange bell peppers, pistachios",
            "clinical_mechanism": (
                "Evidence for digital eye strain is limited. Lopresti & Smith (Frontiers in Nutrition, 2025; industry funded) "
                "found no statistically significant overall improvement in digital eye strain compared with placebo. "
                "Ask a doctor before taking supplements."
            ),
            "priority": "Grade: Limited",
            "source_ids": ["lopresti_2025"],
        },
        {
            "nutrient": "Berries & Plant Foods",
            "icon": "🫐",
            "grade": "General health",
            "dosage": "Balanced dietary variety",
            "benefit": "General nutrition only — no clinical claim for reducing digital eye strain",
            "benefit_icon": "🥗",
            "food_chips": ["🫐 Blueberries", "🍒 Cherries", "🍇 Blackberries", "🍓 Strawberries"],
            "food_sources": "Fresh berries and colorful fruits as part of an everyday balanced diet",
            "clinical_mechanism": (
                "Included strictly for general dietary health. No verified clinical source in this suite establishes "
                "a direct benefit for screen-related eye strain."
            ),
            "priority": "Grade: General health",
            "source_ids": [],
        },
        {
            "nutrient": "Vitamin A Food Sources",
            "icon": "🥕",
            "grade": "General health",
            "dosage": "Normal dietary intake (avoid unprescribed high-dose supplements)",
            "benefit": "Essential vitamin for general health; no proven digital eye-strain supplement claim",
            "benefit_icon": "🥗",
            "food_chips": ["🥕 Carrots", "🍠 Sweet Potatoes", "🎃 Pumpkin", "🥬 Leafy Greens"],
            "food_sources": "Carrots, sweet potatoes, pumpkin, squash, leafy green vegetables",
            "clinical_mechanism": (
                "Normal dietary Vitamin A supports general nutrition. No direct dose-specific claim for treating "
                "digital asthenopia is made here."
            ),
            "priority": "Grade: General health",
            "source_ids": [],
        },
        {
            "nutrient": "Everyday Fluid Hydration",
            "icon": "💧",
            "grade": "General health",
            "dosage": "Drink water regularly according to thirst and clinician advice",
            "benefit": "Supports general hydration; no specific eye-strain target volume claimed",
            "benefit_icon": "🥤",
            "food_chips": ["💧 Plain Water", "🥥 Water-Rich Foods", "🥒 Cucumber"],
            "food_sources": "Plain drinking water and water-rich foods throughout the day",
            "clinical_mechanism": (
                "Staying reasonably hydrated is a sound general-health habit. No specific liter target or percentage "
                "tear-film threshold is claimed without clinical evidence."
            ),
            "priority": "Grade: General health",
            "source_ids": [],
        },
    ]


def calculate_divergence_index(
    survey_score: float,
    blink_rate: float | None = None,
    pump_efficiency: float | None = None,
) -> dict[str, Any]:
    """Cross-compare self-reported habit strain index against webcam blink observations."""
    if blink_rate is None:
        return {
            "has_camera_data": False,
            "quadrant": "Survey Only (Webcam Unpaired)",
            "divergence_score": 0.0,
            "silent_risk": False,
            "badge_color": "#64748B",
            "interpretation": "Run the 60-second webcam diagnostic to compare your habit estimate against observed blinking.",
        }

    subj_stress_pct = (min(15.0, max(0.0, survey_score)) / 15.0) * 100.0
    obj_suppression_pct = max(0.0, min(100.0, (18.0 - blink_rate) / 14.0 * 100.0))

    if pump_efficiency is not None:
        incomplete_penalty = (100.0 - pump_efficiency) * 0.4
        obj_suppression_pct = min(100.0, obj_suppression_pct + incomplete_penalty)

    delta = obj_suppression_pct - subj_stress_pct

    if subj_stress_pct <= 30.0 and obj_suppression_pct >= 60.0:
        quadrant = "Low Reported Symptoms / Lower Blink Rate"
        badge_color = "#EF4444"
        silent_risk = True
        interp = (
            f"Note: Estimated survey discomfort is low, while observed webcam blink frequency "
            f"({blink_rate:.1f}/min) is low during reading. Remember to blink fully and take regular screen breaks."
        )
    elif subj_stress_pct >= 55.0 and obj_suppression_pct >= 55.0:
        quadrant = "Higher Estimated Strain & Lower Blink Rate"
        badge_color = "#EF4444"
        silent_risk = False
        interp = (
            f"Both your habit score and observed blink rate ({blink_rate:.1f}/min) suggest screen-viewing fatigue. "
            "Taking a short break away from the display is advisable."
        )
    elif subj_stress_pct <= 35.0 and obj_suppression_pct <= 35.0:
        quadrant = "Low Strain & Preserved Blinking"
        badge_color = "#10B981"
        silent_risk = False
        interp = (
            f"Lower estimated discomfort aligns with steady observed blinking ({blink_rate:.1f}/min) during the reading check."
        )
    else:
        quadrant = "Mixed Strain & Blink Pattern"
        badge_color = "#F59E0B"
        silent_risk = False
        interp = (
            f"Moderate difference between estimated habit strain and observed blink rate ({blink_rate:.1f}/min). "
            "Check lighting, viewing distance, and break frequency."
        )

    return {
        "has_camera_data": True,
        "quadrant": quadrant,
        "divergence_score": round(delta, 1),
        "silent_risk": silent_risk,
        "badge_color": badge_color,
        "subjective_pct": round(subj_stress_pct, 1),
        "objective_pct": round(obj_suppression_pct, 1),
        "interpretation": interp,
    }


def simulate_5year_ocular_projection(
    screen_hours: float,
    breaks_per_hr: int,
    years: int,
) -> dict[str, Any]:
    """Illustrative simulation with assumed numbers. Not from your data or any clinical study."""
    exposure_factor = max(0.5, screen_hours / 6.0)
    break_deficiency = max(0.2, (3.0 - breaks_per_hr) / 3.0)
    risk_scalar = exposure_factor * (1.0 + break_deficiency * 0.8)

    unmitigated_index = min(100.0, 15.0 + (years * 14.0 * risk_scalar))
    mitigated_index = min(18.0, max(5.0, 10.0 - (years * 0.5)))

    return {
        "years": years,
        "disclaimer": "Illustrative simulation with assumed numbers. Not from your data or any clinical study.",
        "unmitigated_strain_index": round(unmitigated_index, 1),
        "mitigated_strain_index": round(mitigated_index, 1),
    }
