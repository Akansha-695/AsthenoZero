"""Verified scientific references, evidence grades, and Ayurvedic/traditional remedies for AsthenoZero.

Every clinical or health reference listed here corresponds exclusively to a verified source
that was reviewed for this project. Unsupported claims are explicitly excluded or graded
as 'Traditional only' / 'General health' / 'Avoid at home'.
"""

from __future__ import annotations

from typing import Any


MEDICAL_DISCLAIMER = "Information only. Not a diagnosis or treatment."

EVIDENCE_GRADES: dict[str, dict[str, str]] = {
    "Supported": {
        "label": "Supported",
        "color": "#10B981",
        "bg_dark": "rgba(16, 185, 129, 0.16)",
        "bg_light": "#ECFDF5",
        "text_light": "#065F46",
        "description": "Backed by clinical guidelines or consistent research evidence for symptom relief or safe care.",
    },
    "Mixed": {
        "label": "Mixed",
        "color": "#F59E0B",
        "bg_dark": "rgba(245, 158, 11, 0.16)",
        "bg_light": "#FFFBEB",
        "text_light": "#92400E",
        "description": "Research studies show conflicting findings; large trials may show no clear benefit over placebo.",
    },
    "Limited": {
        "label": "Limited",
        "color": "#38BDF8",
        "bg_dark": "rgba(56, 189, 248, 0.16)",
        "bg_light": "#EFF6FF",
        "text_light": "#1E40AF",
        "description": "Only small, preliminary, clinic-specific, or negative/inconclusive trials exist.",
    },
    "Traditional only": {
        "label": "Traditional only",
        "color": "#A855F7",
        "bg_dark": "rgba(168, 85, 247, 0.16)",
        "bg_light": "#F5F3FF",
        "text_light": "#5B21B6",
        "description": "Rooted in yoga or traditional care; no clinical trials prove eye-strain reduction.",
    },
    "General health": {
        "label": "General health",
        "color": "#06B6D4",
        "bg_dark": "rgba(6, 182, 212, 0.16)",
        "bg_light": "#ECFEFF",
        "text_light": "#155E75",
        "description": "Part of balanced nutrition and hydration; no proven direct effect on digital eye strain.",
    },
    "Avoid": {
        "label": "Avoid",
        "color": "#EF4444",
        "bg_dark": "rgba(239, 68, 68, 0.16)",
        "bg_light": "#FEF2F2",
        "text_light": "#991B1B",
        "description": "Unsafe for home use because of serious infection, injury, or sterility risk.",
    },
}


def get_grade_meta(grade: str) -> dict[str, str]:
    """Return display metadata for an evidence grade, mapping variants cleanly."""
    if grade in EVIDENCE_GRADES:
        return EVIDENCE_GRADES[grade]
    if grade.lower().startswith("avoid"):
        meta = dict(EVIDENCE_GRADES["Avoid"])
        meta["label"] = grade
        return meta
    return {
        "label": grade,
        "color": "#64748B",
        "bg_dark": "rgba(100, 116, 139, 0.16)",
        "bg_light": "#F1F5F9",
        "text_light": "#334155",
        "description": "Evidence classification.",
    }


VERIFIED_SOURCES: dict[str, dict[str, str]] = {
    "sheppard_2018": {
        "id": "sheppard_2018",
        "short_label": "Sheppard & Wolffsohn, BMJ Open Ophthalmol 2018",
        "citation": "Sheppard AL, Wolffsohn JS. Digital eye strain: prevalence, measurement and amelioration. BMJ Open Ophthalmology 2018;3(1):e000146.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/29963645/",
        "what_it_found": (
            "Reviewed digital eye strain symptoms, reduced blink frequency and incomplete blinking during screen use, "
            "and practical ergonomic, optical, and ocular-surface management strategies."
        ),
    },
    "cochrane_2023": {
        "id": "cochrane_2023",
        "short_label": "Cochrane Review, 2023 (Blue-light lenses)",
        "citation": "Cochrane Review 2023: Blue-light filtering spectacle lenses for visual performance, sleep, and macular health in adults (CD013244).",
        "url": "https://pubmed.ncbi.nlm.nih.gov/37593770/",
        "what_it_found": (
            "Found that blue-light filtering lenses may make little or no difference to short-term eye strain compared "
            "with standard non-filtering lenses; evidence on sleep quality and macular health was inconclusive."
        ),
    },
    "dream_2018": {
        "id": "dream_2018",
        "short_label": "DREAM Trial, N Engl J Med / NEI 2018",
        "citation": "Dry Eye Assessment and Management (DREAM) Study, N Engl J Med 2018 (NEI summary): Omega-3s / fish oil supplements no better than placebo for dry eye.",
        "url": "https://www.nei.nih.gov/about/news-and-events/news/omega-3s-fish-oil-supplements-no-better-placebo-dry-eye",
        "what_it_found": (
            "A large multicenter randomized clinical trial found that daily omega-3 fish oil supplements were no better "
            "than placebo at relieving moderate-to-severe dry eye symptoms."
        ),
    },
    "lopresti_2025": {
        "id": "lopresti_2025",
        "short_label": "Lopresti & Smith, Front Nutr 2025",
        "citation": "Lopresti AL, Smith SJ. Lutein/zeaxanthin in high screen users. Frontiers in Nutrition 2025;12:1522302.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11830589/",
        "what_it_found": (
            "Randomized trial in high screen users found no statistically significant overall eye-strain benefit from "
            "lutein/zeaxanthin supplementation compared with placebo (study was industry funded)."
        ),
    },
    "tfos_dews2_2017": {
        "id": "tfos_dews2_2017",
        "short_label": "TFOS DEWS II Management Report, 2017",
        "citation": "TFOS DEWS II Management and Therapy Report. Ocular Surface 2017;15(3):575-628.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/28736343/",
        "what_it_found": (
            "International consensus report outlining staged dry-eye management, including eyelid hygiene and warm "
            "compresses for Meibomian gland dysfunction, ocular lubricants, and environmental modifications."
        ),
    },
    "dhiman_2012": {
        "id": "dhiman_2012",
        "short_label": "Dhiman KS et al., Ayu 2012",
        "citation": "Dhiman KS et al. Ayurvedic management in computer vision syndrome: pilot study. Ayu 2012;33(3):391-395.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3665100",
        "what_it_found": (
            "Small pilot study exploring supervised Ayurvedic therapies for computer vision syndrome; offers early "
            "exploratory observations rather than large controlled trial proof."
        ),
    },
    "timmapur_2020": {
        "id": "timmapur_2020",
        "short_label": "Timmapur & Fiaz, Ayu 2020",
        "citation": "Timmapur GM, Fiaz S. Triphala Ghrita and Goghrita Manda Tarpana in dry eye. Ayu 2020;41(1):52-57.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8415239",
        "what_it_found": (
            "Small clinical study evaluating clinic-based medicated ghee eye-bath procedures (Tarpana) in dry eye; "
            "evidence remains limited and applies strictly to practitioner-administered clinical care."
        ),
    },
    "fda_eyedrops": {
        "id": "fda_eyedrops",
        "short_label": "US FDA: Safe Eye Drop Use",
        "citation": "U.S. Food & Drug Administration (FDA): What You Should Know About Eye Drops.",
        "url": "https://www.fda.gov/drugs/buying-using-medicine-safely/what-you-should-know-about-eye-drops",
        "what_it_found": (
            "Explains that eye drops and anything instilled onto the eye must be sterile; unsterile or contaminated "
            "liquids can cause severe eye infections and permanent vision loss."
        ),
    },
    "schollhorn_2023": {
        "id": "schollhorn_2023",
        "short_label": "Schollhorn I et al., Commun Biol 2023",
        "citation": "Schollhorn I et al. Melanopic irradiance and evening display light. Communications Biology 2023.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9974389",
        "what_it_found": (
            "Controlled lab study linking lower melanopic irradiance in evening display light to easier sleep onset; "
            "it did not evaluate consumer phone night-mode settings or test whether night mode reduces eye strain."
        ),
    },
    "aao_computers": {
        "id": "aao_computers",
        "short_label": "AAO: Computers & Eye Strain",
        "citation": "American Academy of Ophthalmology (AAO): Computers, Digital Devices and Eye Strain.",
        "url": "https://www.aao.org/eye-health/glasses-contacts/computer-usage",
        "what_it_found": (
            "Provides practical clinical guidance: sit roughly arm's length from the screen, gaze slightly downward, "
            "reduce glare, take periodic 20-20-20 breaks, and remember to blink."
        ),
    },
    "nhs_dry_eyes": {
        "id": "nhs_dry_eyes",
        "short_label": "NHS: Dry Eyes Guidance",
        "citation": "UK National Health Service (NHS): Dry eyes — self-care and when to get urgent help.",
        "url": "https://www.nhs.uk/symptoms/dry-eyes/",
        "what_it_found": (
            "Advises gentle eyelid hygiene, warm compresses, screen breaks, avoiding direct air drafts, safe contact "
            "lens care, and seeking urgent care for sudden vision changes, red painful eyes, or flashes."
        ),
    },
    "talens_2022": {
        "id": "talens_2022",
        "short_label": "Talens-Estarelles et al., Cont Lens Anterior Eye",
        "citation": "Talens-Estarelles C et al. Testing the 20-20-20 rule. Contact Lens & Anterior Eye.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/35963776/",
        "what_it_found": (
            "Clinical evaluation testing scheduled 20-20-20 visual break reminders during computer work "
            "(citation link provided for reference)."
        ),
    },
}

VERIFIED_SOURCE_LIST: list[dict[str, str]] = list(VERIFIED_SOURCES.values())


def format_source_links_html(source_ids: list[str], dark: bool = True) -> str:
    """Render clickable HTML source badges/links for verified source IDs."""
    if not source_ids:
        muted = "#94A3B8" if dark else "#64748B"
        return f'<span style="font-size:0.75rem; color:{muted}; font-style:italic;">No clinical trial citation (Traditional / general wellness only)</span>'

    link_color = "#38BDF8" if dark else "#0369A1"
    chip_bg = "rgba(56, 189, 248, 0.10)" if dark else "#EFF6FF"
    chip_border = "rgba(56, 189, 248, 0.28)" if dark else "#BFDBFE"
    links = []
    for sid in source_ids:
        src = VERIFIED_SOURCES.get(sid)
        if not src:
            continue
        links.append(
            f'<a href="{src["url"]}" target="_blank" rel="noopener noreferrer" '
            f'style="display:inline-block; font-size:0.74rem; color:{link_color}; '
            f'background:{chip_bg}; border:1px solid {chip_border}; border-radius:999px; '
            f'padding:2px 8px; margin:2px 4px 2px 0; text-decoration:none; font-weight:600;">'
            f'{src["short_label"]} &nearr;</a>'
        )
    return "".join(links)


# ---------------------------------------------------------------------------
# Original inline SVG illustrations for Ayurvedic & Traditional Remedies
# (Self-contained vector graphics; no external links or copyright issues)
# ---------------------------------------------------------------------------

_SVG_WARM_COMPRESS = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Warm compress illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#10B981" stroke-width="1.5"/>
  <path d="M26 42 Q60 28 94 42 Q60 56 26 42 Z" fill="#1E293B" stroke="#94A3B8" stroke-width="1.5"/>
  <rect x="28" y="31" width="64" height="22" rx="8" fill="#0EA5E9" fill-opacity="0.28" stroke="#38BDF8" stroke-width="1.5"/>
  <path d="M40 26 Q42 19 40 13 M60 25 Q62 18 60 12 M80 26 Q82 19 80 13" stroke="#F59E0B" stroke-width="2" fill="none" stroke-linecap="round"/>
</svg>"""

_SVG_PALMING = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Palming relaxation illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#A855F7" stroke-width="1.5"/>
  <circle cx="43" cy="40" r="14" fill="#312E81" stroke="#A855F7" stroke-width="1.5"/>
  <circle cx="77" cy="40" r="14" fill="#312E81" stroke="#A855F7" stroke-width="1.5"/>
  <path d="M35 41 Q43 46 51 41" stroke="#E2E8F0" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <path d="M69 41 Q77 46 85 41" stroke="#E2E8F0" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <path d="M27 56 Q33 20 52 24 Q58 38 50 58 Z" fill="#C084FC" fill-opacity="0.22" stroke="#C084FC" stroke-width="1.3"/>
  <path d="M93 56 Q87 20 68 24 Q62 38 70 58 Z" fill="#C084FC" fill-opacity="0.22" stroke="#C084FC" stroke-width="1.3"/>
</svg>"""

_SVG_TRATAKA = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Short blinked Trataka illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#A855F7" stroke-width="1.5"/>
  <rect x="55" y="40" width="10" height="24" rx="2" fill="#E2E8F0"/>
  <path d="M60 15 Q68 26 60 36 Q52 26 60 15 Z" fill="#F59E0B"/>
  <path d="M60 22 Q64 28 60 34 Q56 28 60 22 Z" fill="#FEF08A"/>
  <circle cx="60" cy="26" r="16" fill="none" stroke="#F59E0B" stroke-opacity="0.35" stroke-dasharray="3 3"/>
  <text x="60" y="70" text-anchor="middle" font-size="7.5" fill="#CBD5E1" font-family="sans-serif">Blink freely (30-60s)</text>
</svg>"""

_SVG_COOL_REST = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Cool clean eyelid rest illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#06B6D4" stroke-width="1.5"/>
  <circle cx="42" cy="39" r="15" fill="#10B981" fill-opacity="0.25" stroke="#34D399" stroke-width="1.8"/>
  <circle cx="42" cy="39" r="9" fill="none" stroke="#6EE7B7" stroke-width="1" stroke-dasharray="2 2"/>
  <circle cx="78" cy="39" r="15" fill="#10B981" fill-opacity="0.25" stroke="#34D399" stroke-width="1.8"/>
  <circle cx="78" cy="39" r="9" fill="none" stroke="#6EE7B7" stroke-width="1" stroke-dasharray="2 2"/>
  <text x="60" y="67" text-anchor="middle" font-size="7.5" fill="#CBD5E1" font-family="sans-serif">Closed eyelids only</text>
</svg>"""

_SVG_NETRA_TARPANA = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Clinic-only Netra Tarpana illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-width="1.5"/>
  <rect x="34" y="24" width="52" height="24" rx="12" fill="#F59E0B" fill-opacity="0.22" stroke="#FBBF24" stroke-width="2"/>
  <path d="M44 36 Q60 29 76 36 Q60 43 44 36 Z" fill="#1E293B" stroke="#E2E8F0" stroke-width="1.3"/>
  <circle cx="60" cy="36" r="4" fill="#38BDF8"/>
  <rect x="26" y="54" width="68" height="14" rx="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1"/>
  <text x="60" y="63.5" text-anchor="middle" font-size="7.5" fill="#38BDF8" font-family="sans-serif" font-weight="bold">CLINIC ONLY</text>
</svg>"""

_SVG_AVOID_HOMEMADE = """<svg viewBox="0 0 120 76" width="120" height="76" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Avoid homemade eye drops illustration">
  <rect x="4" y="4" width="112" height="68" rx="12" fill="#0F172A" stroke="#EF4444" stroke-width="1.8"/>
  <path d="M52 22 L68 22 L66 48 Q60 54 54 48 Z" fill="#334155" stroke="#94A3B8" stroke-width="1.4"/>
  <circle cx="60" cy="38" r="21" fill="none" stroke="#EF4444" stroke-width="3"/>
  <line x1="45" y1="23" x2="75" y2="53" stroke="#EF4444" stroke-width="3" stroke-linecap="round"/>
  <text x="60" y="68" text-anchor="middle" font-size="7.5" fill="#FCA5A5" font-family="sans-serif" font-weight="bold">NEVER PUT IN EYES</text>
</svg>"""


AYURVEDIC_REMEDIES: list[dict[str, Any]] = [
    {
        "id": "warm_compress",
        "name": "Warm Compress for Eyelids",
        "tradition": "Clinical Ocular Care & Traditional Swedana-Inspired Care",
        "what_it_is": "Gentle, moist warmth applied over closed eyelids to soften thickened eyelid oils and soothe surface discomfort.",
        "steps": [
            "Wash your hands thoroughly with soap and water.",
            "Soak a clean, lint-free cloth in warm (never hot) clean water and test the temperature on the inside of your wrist.",
            "Close your eyes and rest the warm cloth gently over your closed eyelids for 5 to 10 minutes without pressing hard.",
            "Use a fresh clean cloth every time; re-warm gently if it cools.",
        ],
        "safety_note": "Must be warm, not hot, to avoid eyelid skin burns. Always use a freshly cleaned cloth each session.",
        "grade": "Supported",
        "evidence_note": (
            "Supported by international dry-eye management guidelines (TFOS DEWS II) and NHS self-care advice "
            "for soothing eyelids and loosening oil-gland secretions."
        ),
        "source_ids": ["tfos_dews2_2017", "nhs_dry_eyes"],
        "svg_illustration": _SVG_WARM_COMPRESS,
    },
    {
        "id": "palming",
        "name": "Palming (Gentle Darkness Rest)",
        "tradition": "Yoga & Traditional Eye Relaxation",
        "what_it_is": "Cupping warm hands lightly over closed eyes to block out bright screen glare and give your eyes a brief break.",
        "steps": [
            "Sit comfortably with your elbows supported on a desk or cushion.",
            "Rub your clean palms together for a few seconds until gently warm.",
            "Close your eyes and cup your palms lightly over the bony eye sockets without touching or pressing on the eyeballs.",
            "Breathe slowly and rest in comfortable darkness for 30 to 60 seconds.",
        ],
        "safety_note": "Do not press on the eyeballs or apply mechanical pressure to the eyes.",
        "grade": "Traditional only",
        "evidence_note": (
            "Traditional relaxation habit only. No clinical trials establish that palming treats refractive error or digital eye strain."
        ),
        "source_ids": [],
        "svg_illustration": _SVG_PALMING,
    },
    {
        "id": "trataka_short",
        "name": "Trataka (Short Version Only — With Free Blinking)",
        "tradition": "Hatha Yoga (Adapted Safely for Screen Users)",
        "what_it_is": "Brief, relaxed visual fixation on a steady point or soft candle flame at eye level, keeping natural blinking intact.",
        "steps": [
            "Place a single steady point or calm light source at arm's length and comfortable eye level without drafts.",
            "Look softly at the point for 30 to 60 seconds only while blinking freely whenever you feel the urge.",
            "Close your eyes gently afterward and rest for 30 seconds before returning to work.",
        ],
        "safety_note": (
            "Warning: Classic trataka asks practitioners to stare without blinking until eyes water, which can worsen dry eyes. "
            "Only use this short 30–60 second version and blink freely. Stop immediately if eyes burn or feel strained."
        ),
        "grade": "Traditional only",
        "evidence_note": (
            "Traditional yogic concentration practice; no clinical trial shows eye-strain benefit. Reduced blinking during staring worsens tear evaporation."
        ),
        "source_ids": ["sheppard_2018"],
        "svg_illustration": _SVG_TRATAKA,
    },
    {
        "id": "cool_cloth_rest",
        "name": "Cool Clean Cucumber or Cloth Eyelid Rest",
        "tradition": "Traditional Home Cooling Care",
        "what_it_is": "Placing clean, cool damp cloths or washed chilled cucumber slices over closed eyelids for short-term soothing comfort.",
        "steps": [
            "Wash your face, hands, and any cloth or fresh cucumber thoroughly with clean water.",
            "Close both eyes tightly and keep them closed for the entire rest period.",
            "Place the cool clean cloth or slices gently over the closed outer eyelids for 5 to 10 minutes.",
            "Rinse closed eyelids gently with clean water afterward if cucumber residue remains before opening your eyes.",
        ],
        "safety_note": "Never squeeze or put cucumber juice or unsterile liquid directly into the open eye.",
        "grade": "Traditional only",
        "evidence_note": (
            "Traditional soothing comfort measure only. Cool compresses are used for comfort, with no clinical trial proving treatment of digital eye strain."
        ),
        "source_ids": [],
        "svg_illustration": _SVG_COOL_REST,
    },
    {
        "id": "netra_tarpana",
        "name": "Netra / Akshi Tarpana (Medicated Ghee Eye Bath)",
        "tradition": "Ayurvedic Ophthalmology (Shalakya Tantra)",
        "what_it_is": "A specialized clinical Ayurvedic therapy where sterile medicated ghee is retained over the eyes inside a practitioner-built dough ring.",
        "steps": [
            "Do NOT prepare or attempt this procedure at home.",
            "Consult a qualified, licensed Ayurvedic ophthalmologist (BAMS / MS Shalakya Tantra) in a sterile clinic setting.",
            "Ensure any active eye infection, conjunctivitis, or corneal ulcer is ruled out prior to practitioner evaluation.",
        ],
        "safety_note": "Strictly clinic-only under a qualified Ayurvedic doctor. Never pour homemade ghee or oils into your eyes at home.",
        "grade": "Limited",
        "evidence_note": (
            "Evaluated only in small clinical studies (Dhiman et al., 2012; Timmapur & Fiaz, 2020); "
            "large randomized evidence is lacking and US FDA guidance stresses that eye products must remain sterile."
        ),
        "source_ids": ["dhiman_2012", "timmapur_2020", "fda_eyedrops"],
        "svg_illustration": _SVG_NETRA_TARPANA,
    },
    {
        "id": "avoid_homemade_drops",
        "name": "Home-Made Eye Drops or Washes (Rose Water, Triphala, Honey, Breast Milk)",
        "tradition": "Traditional / Folk Home Mixtures (Unsafe for Ocular Instillation)",
        "what_it_is": "Putting kitchen, herbal, floral, honey, or homemade liquid mixtures directly onto the ocular surface.",
        "steps": [
            "Do NOT apply homemade rose water, triphala decoctions, honey, oils, milk, or unboiled/tap water into the eye.",
            "If you need eye lubrication, ask a pharmacist, optometrist, or ophthalmologist for sterile, sealed pharmacy artificial tears.",
            "If you accidentally put non-sterile liquid in your eye and develop pain, redness, or blur, seek urgent medical care.",
        ],
        "safety_note": (
            "High risk of severe bacterial, fungal, or Acanthamoeba corneal infection, corneal ulceration, and permanent vision loss."
        ),
        "grade": "Avoid at home",
        "evidence_note": (
            "US FDA and NHS guidance explicitly emphasize that eye drops must be sterile; non-sterile liquids placed in the eye can cause serious sight-threatening infections."
        ),
        "source_ids": ["fda_eyedrops", "nhs_dry_eyes"],
        "svg_illustration": _SVG_AVOID_HOMEMADE,
    },
]
