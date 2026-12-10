"""General screen-care guidance and verified references shared across AsthenoZero."""

from __future__ import annotations

from eyeguard.evidence import VERIFIED_SOURCE_LIST

# Structured care sections where every tip carries an evidence grade and verified source IDs.
CARE_TIP_SECTIONS = [
    {
        "title": "During screen sessions",
        "tips": [
            {
                "text": "Position the screen roughly arm's length away and keep the top of the display at or slightly below eye level so you look slightly downward.",
                "grade": "Supported",
                "source_ids": ["aao_computers", "sheppard_2018"],
            },
            {
                "text": "Take regular short breaks — such as the 20-20-20 approach (looking about 20 feet away for 20 seconds every 20 minutes) — to rest close-up focusing.",
                "grade": "Supported",
                "source_ids": ["aao_computers", "nhs_dry_eyes", "talens_2022"],
            },
            {
                "text": "Remember to blink naturally and completely during concentrated reading; deliberate gentle full blinks can help refresh the tear surface.",
                "grade": "Supported",
                "source_ids": ["aao_computers", "sheppard_2018", "tfos_dews2_2017"],
            },
            {
                "text": "Blue-light filtering spectacle lenses are not supported as a cure for eye strain; a 2023 Cochrane review found they may make little or no difference to short-term eye strain.",
                "grade": "Mixed",
                "source_ids": ["cochrane_2023"],
            },
        ],
    },
    {
        "title": "Make your surroundings comfortable",
        "tips": [
            {
                "text": "Reduce screen glare and harsh reflections by adjusting monitor tilt, closing blinds, or using a matte screen filter, and match screen brightness roughly to room lighting.",
                "grade": "Supported",
                "source_ids": ["aao_computers"],
            },
            {
                "text": "Avoid sitting where heating, air conditioning, or fans blow dry air directly toward your eyes; consider a room humidifier if indoor air is very dry.",
                "grade": "Supported",
                "source_ids": ["nhs_dry_eyes"],
            },
            {
                "text": "If you wear contact lenses and notice dryness or discomfort, follow sterile lens hygiene strictly, avoid sleeping in lenses unless prescribed, and ask an eye-care professional.",
                "grade": "Supported",
                "source_ids": ["nhs_dry_eyes", "fda_eyedrops"],
            },
            {
                "text": "Lower melanopic display light in the evening was linked to easier sleep onset in one lab study, though consumer night-mode settings are not proven to reduce eye strain.",
                "grade": "Limited",
                "source_ids": ["schollhorn_2023"],
            },
        ],
    },
    {
        "title": "Use AsthenoZero responsibly",
        "tips": [
            {
                "text": "Compare your own habit diary entries over time rather than treating one day, one survey estimate, or one camera test as a medical diagnosis.",
                "grade": "General health",
                "source_ids": [],
            },
            {
                "text": "The webcam blink test depends on lighting, camera placement, and glasses, and serves only as an observational reflection check.",
                "grade": "General health",
                "source_ids": ["sheppard_2018"],
            },
            {
                "text": "Never place unsterile homemade liquids, rose water, oils, or herbal washes into the eyes; use only sterile commercial eye drops if needed.",
                "grade": "Avoid",
                "source_ids": ["fda_eyedrops", "nhs_dry_eyes"],
            },
        ],
    },
]

# Backward-compatible tuple structure for any callers expecting (section_title, list[str])
CARE_SECTIONS: list[tuple[str, list[str]]] = [
    (section["title"], [tip["text"] for tip in section["tips"]])
    for section in CARE_TIP_SECTIONS
]

URGENT_GUIDANCE = [
    "Sudden vision loss, blurry blind spot, or sudden distortion in one or both eyes",
    "Eye pain (severe, deep, or worsening ocular ache)",
    "New flashes of light or sudden shower of floaters",
    "New double vision (diplopia)",
    "Recent eye injury, chemical splash, or suspected foreign body",
    "Red painful eye (especially if you wear contact lenses)",
]

CARE_SOURCES: list[tuple[str, str]] = [
    (src["citation"], src["url"]) for src in VERIFIED_SOURCE_LIST
]
