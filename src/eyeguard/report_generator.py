"""Printable summary report generator for AsthenoZero (HTML -> Print-to-PDF)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from eyeguard.clinical_pathology import (
    get_ophthalmic_dietary_protocol,
    get_vulnerable_conditions,
)
from eyeguard.evidence import (
    AYURVEDIC_REMEDIES,
    EVIDENCE_GRADES,
    MEDICAL_DISCLAIMER,
    VERIFIED_SOURCE_LIST,
    format_source_links_html,
    get_grade_meta,
)
from eyeguard.theme import render_risk_gauge_svg


def _render_grade_badge_light(grade: str) -> str:
    meta = get_grade_meta(grade)
    return (
        f'<span style="display:inline-block; font-size:0.72rem; font-weight:700; '
        f'color:{meta["text_light"]}; background:{meta["bg_light"]}; '
        f'border:1px solid {meta["color"]}; border-radius:4px; padding:2px 7px;">'
        f'{meta["label"]}</span>'
    )


def generate_clinical_html_report(
    habit_data: dict[str, Any],
    risk_analysis: dict[str, Any],
    blink_data: dict[str, Any] | None = None,
    model_status: dict[str, Any] | None = None,
) -> str:
    """Generate a self-contained printable HTML summary report with inline SVGs & verified sources."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    score = float(risk_analysis.get("estimated_score", 0.0))
    severity = risk_analysis.get("severity", "Unassessed")
    summary = risk_analysis.get("summary_text", "")

    model_info = model_status or {}
    model_version = model_info.get("version", 1)
    training_rows = model_info.get("training_rows", 139)
    last_retrain_date = model_info.get("last_retrain_date", "Initial baseline")

    raw_vision = str(habit_data.get("vision_correction", "N/A"))
    nightlight_val = str(habit_data.get("nightlight_mode", "Not recorded"))

    vision_note = ""
    if raw_vision == "Blue-light / computer glasses (no power)":
        vision_note = (
            "<div style='font-size:0.74rem; color:#475569; margin-top:2px;'>"
            "Note: Treated as 'No' power for prediction if not yet learned by model. "
            "Cochrane 2023 found blue-light lenses may not reduce eye strain.</div>"
        )

    nightlight_note = (
        "<div style='font-size:0.74rem; color:#475569; margin-top:2px;'>"
        "Lab research (Schollhorn 2023) linked lower evening melanopic light to sleep onset, "
        "but did not test phone night-mode or prove eye-strain reduction.</div>"
    )

    # Drivers list
    drivers_html = ""
    for driver in risk_analysis.get("risk_drivers", []):
        drivers_html += f"""
        <li style="margin-bottom: 6px;">
            <strong>{driver['factor']}</strong> ({driver['impact']} Impact): {driver['detail']}
        </li>
        """
    if not drivers_html:
        drivers_html = "<li>No primary behavioral habit flags identified.</li>"

    # Protective factors
    protective_html = ""
    for prot in risk_analysis.get("protective_factors", []):
        protective_html += f"""
        <li style="margin-bottom: 6px;">
            <strong>{prot['factor']}</strong>: {prot['detail']}
        </li>
        """
    if not protective_html:
        protective_html = "<li>None recorded.</li>"

    # Clinical recommendations
    recs_html = ""
    for rec in risk_analysis.get("clinical_recommendations", []):
        priority_color = "#DC2626" if rec["priority"] == "High" else "#0284C7"
        src_links = format_source_links_html(rec.get("source_ids", []), dark=False)
        recs_html += f"""
        <div style="border-left: 3px solid {priority_color}; padding-left: 12px; margin-bottom: 14px;">
            <div style="font-size: 0.8rem; text-transform: uppercase; color: {priority_color}; font-weight: 700;">
                {rec['category']} &bull; {rec['priority']} Priority
            </div>
            <div style="font-weight: 600; font-size: 0.95rem; color: #0F172A; margin: 2px 0;">
                {rec['title']}
            </div>
            <div style="font-size: 0.85rem; color: #334155; line-height: 1.5; margin-bottom: 4px;">
                {rec['action']}
            </div>
            <div>{src_links}</div>
        </div>
        """

    # Blink diagnostic section
    if blink_data and blink_data.get("phase") == "complete" and blink_data.get("blink_rate") is not None:
        rate = float(blink_data["blink_rate"])
        count = int(blink_data["blink_count"])
        coverage = float(blink_data["coverage_percent"])
        quality = blink_data.get("quality", "Standard")
        pump_eff = float(blink_data.get("meibomian_pump_efficiency", 100.0))

        if rate < 8:
            interp = "Lower observed blink rate during screen reading (< 8/min). Practice full blinks and regular breaks."
            interp_color = "#DC2626"
        elif rate < 14:
            interp = "Moderate observed blink frequency during reading (8-14/min)."
            interp_color = "#D97706"
        else:
            interp = "Steady blink frequency maintained (> 14/min)."
            interp_color = "#059669"

        blink_html = f"""
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin: 16px 0;">
            <h3 style="margin-top:0; color:#0F172A; font-size:1.05rem;">Webcam Blink Check Summary (60s Reading Task)</h3>
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 10px; font-size: 0.9rem;">
                <tr>
                    <td style="padding: 6px; border-bottom: 1px solid #E2E8F0;"><strong>Estimated Blink Rate:</strong></td>
                    <td style="padding: 6px; border-bottom: 1px solid #E2E8F0; font-weight: 700; color: #0284C7;">{rate:.1f} blinks/min</td>
                    <td style="padding: 6px; border-bottom: 1px solid #E2E8F0;"><strong>Total Blinks Detected:</strong></td>
                    <td style="padding: 6px; border-bottom: 1px solid #E2E8F0;">{count} (Full closure ratio: {pump_eff:.0f}%)</td>
                </tr>
                <tr>
                    <td style="padding: 6px;"><strong>Tracking Coverage:</strong></td>
                    <td style="padding: 6px;">{coverage:.0f}%</td>
                    <td style="padding: 6px;"><strong>Measurement Quality:</strong></td>
                    <td style="padding: 6px;">{quality}</td>
                </tr>
            </table>
            <div style="font-size: 0.85rem; color: {interp_color}; font-weight: 600;">
                Observational Note: {interp}
            </div>
        </div>
        """
    else:
        blink_html = """
        <div style="background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 8px; padding: 12px; margin: 14px 0; font-size: 0.85rem; color: #64748B;">
            Live webcam blink test was not performed or not completed in this session.
        </div>
        """

    # Conditions Section (Tier only, no probability bars)
    conditions = get_vulnerable_conditions(habit_data, score)
    conditions_html = '<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 8px;">'
    for c in conditions:
        c_sources = format_source_links_html(c.get("source_ids", []), dark=False)
        conditions_html += f"""
        <div style="border: 1px solid #E2E8F0; border-left: 4px solid {c['badge_color']}; border-radius: 6px; padding: 10px 12px; background: #F8FAFC; break-inside: avoid;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 4px;">
                <strong style="color: #0F172A; font-size: 0.9rem;">{c['icon']} {c['name']}</strong>
                <span style="font-size: 0.72rem; font-weight: 700; color: {c['badge_color']}; text-transform: uppercase;">{c['severity']}</span>
            </div>
            <p style="font-size: 0.8rem; color: #475569; margin: 4px 0 6px 0; line-height: 1.4;">{c['etiology']}</p>
            <div style="font-size: 0.76rem; color: #0369A1; margin-bottom: 4px;"><strong>Practical Step:</strong> {c['prevention']}</div>
            <div style="font-size: 0.7rem; color: #64748B; margin-bottom: 4px;"><em>{c.get('tier_note', '')}</em></div>
            <div>{c_sources}</div>
        </div>
        """
    conditions_html += "</div>"

    # Dietary Protocol Section
    diet_plan = get_ophthalmic_dietary_protocol(habit_data, score)
    diet_html = f'<div style="font-size:0.78rem; color:#475569; margin-bottom:8px;"><strong>Disclaimer:</strong> {MEDICAL_DISCLAIMER}</div>'
    diet_html += '<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 8px;">'
    for d in diet_plan:
        grade_badge = _render_grade_badge_light(d.get("grade", "General health"))
        d_sources = format_source_links_html(d.get("source_ids", []), dark=False)
        diet_html += f"""
        <div style="border: 1px solid #E2E8F0; border-left: 4px solid #0284C7; border-radius: 6px; padding: 10px 12px; background: #F8FAFC; break-inside: avoid;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 4px; gap:6px;">
                <strong style="color: #0F172A; font-size: 0.88rem;">{d['icon']} {d['nutrient']}</strong>
                {grade_badge}
            </div>
            <div style="font-size: 0.78rem; color: #0F766E; font-weight: 600; margin-bottom: 3px;">Guidance: {d['dosage']}</div>
            <div style="font-size: 0.78rem; color: #334155; margin-bottom: 4px;"><strong>Food Sources:</strong> {d['food_sources']}</div>
            <div style="font-size: 0.74rem; color: #475569; line-height: 1.35; margin-bottom: 4px;">{d['clinical_mechanism']}</div>
            <div>{d_sources}</div>
        </div>
        """
    diet_html += "</div>"

    # Evidence Grade Legend HTML
    legend_chips = "".join(
        f'<span style="display:inline-block; margin:3px 6px 3px 0; font-size:0.74rem; padding:3px 8px; '
        f'border-radius:4px; border:1px solid {m["color"]}; background:{m["bg_light"]}; color:{m["text_light"]};">'
        f'<strong>{m["label"]}:</strong> {m["description"]}</span>'
        for m in EVIDENCE_GRADES.values()
    )

    # Ayurvedic & Traditional Remedies Section (Embedded Inline SVGs)
    remedies_cards_html = ""
    for rem in AYURVEDIC_REMEDIES:
        grade_badge = _render_grade_badge_light(rem["grade"])
        steps_li = "".join(f"<li>{step}</li>" for step in rem["steps"])
        rem_sources = format_source_links_html(rem.get("source_ids", []), dark=False)
        border_col = get_grade_meta(rem["grade"])["color"]
        remedies_cards_html += f"""
        <div style="border: 1px solid #CBD5E1; border-left: 4px solid {border_col}; border-radius: 8px; padding: 12px 14px; background: #F8FAFC; margin-bottom: 12px; break-inside: avoid;">
            <div style="display:flex; gap: 14px; align-items: flex-start;">
                <div style="flex-shrink: 0;">{rem['svg_illustration']}</div>
                <div style="flex: 1;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:4px;">
                        <strong style="color:#0F172A; font-size:0.95rem;">{rem['name']}</strong>
                        {grade_badge}
                    </div>
                    <div style="font-size:0.76rem; color:#475569; margin-bottom:4px;"><strong>Tradition:</strong> {rem['tradition']}</div>
                    <div style="font-size:0.82rem; color:#1E293B; margin-bottom:6px;"><strong>What it is:</strong> {rem['what_it_is']}</div>
                    <div style="font-size:0.79rem; color:#334155; margin-bottom:6px;">
                        <strong>Step-by-step how to:</strong>
                        <ol style="margin:3px 0 0 18px; padding:0;">{steps_li}</ol>
                    </div>
                    <div style="font-size:0.78rem; color:#991B1B; background:#FEF2F2; border:1px solid #FECACA; border-radius:4px; padding:6px 8px; margin-bottom:6px;">
                        <strong>Safety note:</strong> {rem['safety_note']}
                    </div>
                    <div style="font-size:0.77rem; color:#334155; margin-bottom:4px;">
                        <strong>Evidence note:</strong> {rem['evidence_note']}
                    </div>
                    <div>{rem_sources}</div>
                </div>
            </div>
        </div>
        """

    # Full References Section at end of report
    refs_rows_html = ""
    for idx, src in enumerate(VERIFIED_SOURCE_LIST, start=1):
        refs_rows_html += f"""
        <li style="margin-bottom: 8px; font-size: 0.78rem; color: #334155; line-height: 1.45;">
            <strong>{idx}. {src['citation']}</strong><br>
            <span style="color:#475569;"><em>What it found:</em> {src['what_it_found']}</span><br>
            <a href="{src['url']}" target="_blank" style="color:#0369A1;">{src['url']}</a>
        </li>
        """

    gauge_svg = render_risk_gauge_svg(score)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AsthenoZero Summary Report - {now_str}</title>
<style>
    @media print {{
        body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; font-size: 10.5pt; }}
        .no-print {{ display: none; }}
        @page {{ margin: 14mm; }}
    }}
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: #0F172A;
        line-height: 1.5;
        background: #FFFFFF;
        max-width: 880px;
        margin: 0 auto;
        padding: 24px;
    }}
    .header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        border-bottom: 2px solid #0284C7;
        padding-bottom: 16px;
        margin-bottom: 20px;
    }}
    .title-box h1 {{
        font-size: 1.55rem;
        margin: 0;
        color: #0F172A;
    }}
    .title-box p {{
        font-size: 0.85rem;
        color: #64748B;
        margin: 4px 0 0 0;
    }}
    .meta-box {{
        text-align: right;
        font-size: 0.78rem;
        color: #475569;
    }}
    .section-title {{
        font-size: 1.08rem;
        font-weight: 700;
        color: #0F172A;
        border-bottom: 1px solid #E2E8F0;
        padding-bottom: 4px;
        margin-top: 22px;
        margin-bottom: 10px;
    }}
    .habit-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 0.86rem;
        margin-bottom: 16px;
    }}
    .habit-table th, .habit-table td {{
        border: 1px solid #E2E8F0;
        padding: 8px 10px;
        text-align: left;
        vertical-align: top;
    }}
    .habit-table th {{
        background: #F8FAFC;
        font-weight: 600;
        color: #475569;
    }}
    .disclaimer-box {{
        background: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 12px;
        font-size: 0.78rem;
        color: #334155;
        margin-top: 22px;
    }}
    .print-btn {{
        background: #0284C7;
        color: white;
        border: none;
        padding: 10px 18px;
        border-radius: 6px;
        font-weight: 600;
        cursor: pointer;
        font-size: 0.9rem;
    }}
</style>
</head>
<body>

<div class="no-print" style="margin-bottom: 18px; text-align: right;">
    <button class="print-btn" onclick="window.print()">Print / Save as PDF</button>
</div>

<div class="header">
    <div class="title-box">
        <h1>AsthenoZero &bull; Screen Habit &amp; Eye-Care Summary Report</h1>
        <p>{MEDICAL_DISCLAIMER}</p>
    </div>
    <div class="meta-box">
        <strong>Report Date:</strong> {now_str}<br>
        <strong>Document ID:</strong> AZ-{int(datetime.now().timestamp())}<br>
        <strong>Model:</strong> Ridge v{model_version} (N={training_rows}, Updated: {last_retrain_date})
    </div>
</div>

<div style="display: flex; gap: 24px; align-items: center; margin-bottom: 20px;">
    <div style="flex: 1; text-align: center;">
        {gauge_svg}
    </div>
    <div style="flex: 1.4; font-size: 0.9rem;">
        <h3 style="margin-top: 0; color: #0F172A;">Exploratory Habit Risk Band</h3>
        <p style="margin: 6px 0;"><strong>Band:</strong> <span style="font-weight:700; color:#0284C7;">{severity}</span> ({score:.1f} / 15.0)</p>
        <p style="margin: 6px 0; color: #334155;">{summary}</p>
        <div style="background: #EFF6FF; border-left: 3px solid #0284C7; padding: 8px 12px; margin-top: 10px; font-size: 0.8rem; color: #1E40AF;">
            <strong>Note:</strong> Exploratory estimate trained on N={training_rows} survey responses across 5 self-reported symptom items (0–15). Not a clinical diagnosis.
        </div>
    </div>
</div>

<div class="section-title">User Screen Habit Profile</div>
<table class="habit-table">
    <tr>
        <th>Age Cohort</th>
        <td>{habit_data.get('age_group', 'N/A')}</td>
        <th>Daily Screen Time</th>
        <td>{habit_data.get('screen_time_category', 'N/A')}</td>
    </tr>
    <tr>
        <th>Average Sleep</th>
        <td>{habit_data.get('sleep_category', 'N/A')}</td>
        <th>Breaks Per Hour</th>
        <td>{habit_data.get('breaks_per_hour_category', 'N/A')}</td>
    </tr>
    <tr>
        <th>Primary Display Device</th>
        <td>{habit_data.get('primary_device', 'N/A')}</td>
        <th>Glasses / Vision Correction</th>
        <td>{raw_vision}{vision_note}</td>
    </tr>
    <tr>
        <th>Nightlight / Night Mode Used</th>
        <td colspan="3">{nightlight_val}{nightlight_note}</td>
    </tr>
</table>

<div class="section-title">Habit Indicators</div>
<div style="display: flex; gap: 20px; font-size: 0.85rem;">
    <div style="flex: 1;">
        <h4 style="margin: 0 0 6px 0; color: #DC2626;">Risk Drivers:</h4>
        <ul style="padding-left: 18px; margin: 0;">{drivers_html}</ul>
    </div>
    <div style="flex: 1;">
        <h4 style="margin: 0 0 6px 0; color: #059669;">Protective Factors:</h4>
        <ul style="padding-left: 18px; margin: 0;">{protective_html}</ul>
    </div>
</div>

<div class="section-title">Webcam Blink Check Summary</div>
{blink_html}

<div class="section-title">Eye Comfort Areas (Habit-Based Tiers — Not Probabilities)</div>
{conditions_html}

<div class="section-title">Eye Nutrition &amp; Evidence Grades</div>
{diet_html}

<div class="section-title">Ayurvedic &amp; Traditional Remedies</div>
<div style="font-size:0.78rem; color:#475569; margin-bottom:8px;"><strong>Disclaimer:</strong> {MEDICAL_DISCLAIMER}</div>
<div style="margin-bottom:10px;">{legend_chips}</div>
{remedies_cards_html}

<div class="section-title">Personalized Action Plan</div>
{recs_html}

<div class="section-title">References &amp; Evidence Summary</div>
<ul style="padding-left: 14px; list-style: none; margin: 0;">
{refs_rows_html}
</ul>

<div class="disclaimer-box">
    <strong>Medical Disclaimer:</strong> {MEDICAL_DISCLAIMER} This summary is generated for personal reflection and education only. It does not diagnose medical disease or replace examination by a licensed ophthalmologist or optometrist. Seek urgent medical care for sudden vision loss, eye pain, flashes or floaters, double vision, eye injury, or a red painful eye.
</div>

</body>
</html>
"""
    return html
