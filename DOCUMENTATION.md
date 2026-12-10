# AsthenoZero: Technical, Clinical & Architectural Documentation

**Lead Author:** Akansha Kashyap  
**LinkedIn:** [linkedin.com/in/akansha-kashyap-b6a32b362](https://www.linkedin.com/in/akansha-kashyap-b6a32b362)  
**Medical Notice:** Information only. Not a diagnosis or treatment.  
**License:** MIT License — Copyright (c) 2026 Akansha Kashyap ([LICENSE](file:///d:/Eye-Risk/LICENSE))

---

## 1. System Overview

**AsthenoZero** integrates an exploratory survey-based symptom estimator (`Ridge(alpha=5.0)`), an opt-in in-memory MediaPipe webcam blink check, an evidence-graded guidance system, Ayurvedic/traditional remedy education with inline SVGs, an India-focused doctor directory (`Practo` + `Google Maps`), and a quality-gated self-training pipeline.

---

## 2. Verified Evidence Architecture (`src/eyeguard/evidence.py`)

Every health statement across Care Tips, Nutrition, Recommendations, Remedies, References, and the HTML/PDF Report maps strictly to 12 reviewed sources or is explicitly marked `Traditional only`, `General health`, or `Avoid`:

1. **Sheppard AL, Wolffsohn JS.** *Digital eye strain: prevalence, measurement and amelioration.* BMJ Open Ophthalmology 2018;3(1):e000146 (`sheppard_2018`).
2. **Cochrane Review 2023 (CD013244):** *Blue-light filtering spectacle lenses for visual performance, sleep, and macular health in adults* (`cochrane_2023`).
3. **DREAM Trial (N Engl J Med / NEI 2018):** Omega-3 supplements no better than placebo for dry eye (`dream_2018`).
4. **Lopresti AL, Smith SJ.** *Lutein/zeaxanthin in high screen users.* Frontiers in Nutrition 2025;12:1522302 (`lopresti_2025`).
5. **TFOS DEWS II Management and Therapy Report (2017):** Ocular Surface 2017;15(3):575-628 (`tfos_dews2_2017`).
6. **Dhiman KS et al.** *Ayurvedic management in computer vision syndrome: pilot study.* Ayu 2012;33(3):391-395 (`dhiman_2012`).
7. **Timmapur GM, Fiaz S.** *Triphala Ghrita and Goghrita Manda Tarpana in dry eye.* Ayu 2020;41(1):52-57 (`timmapur_2020`).
8. **US FDA:** *What You Should Know About Eye Drops* — sterility requirement (`fda_eyedrops`).
9. **Schollhorn I et al.** *Melanopic irradiance and evening display light.* Commun Biol 2023 (`schollhorn_2023`).
10. **AAO:** *Computers, Digital Devices and Eye Strain* (`aao_computers`).
11. **NHS:** *Dry eyes* (`nhs_dry_eyes`).
12. **Talens-Estarelles et al.:** *Testing the 20-20-20 rule.* Contact Lens & Anterior Eye (`talens_2022`).

### Corrected / Removed Unsupported Claims
* **Omega-3:** Graded `Mixed`; removed invented `1,200 mg` target and TFOS confirmation claim; cites DREAM trial.
* **Lutein & Zeaxanthin:** Graded `Limited`; removed `90% blue light` / internal shield claims; cites 2025 trial showing no significant overall eye-strain benefit.
* **Removed:** Unverified Magnesium/tart-cherry card, unsourced `TBUT < 5s`, invented gland atrophy percentages, `1.5%` dehydration claim, and unvalidated 5-Year Eye Twin percentages.
* **Condition Tiers:** Replaced percentage risk bars with Low / Moderate / High habit tiers labeled not a probability; contact-lens hygiene caution restricted/clarified for contact-lens wearers.
* **Blue-Light Glasses & Nightlight:** No claims of reduced eye strain; cites Cochrane 2023 and Schollhorn 2023 accurately.

---

## 3. Ayurvedic & Traditional Remedies (Web + Report)

Rendered with self-contained inline SVG illustrations (`<svg ...>`) in both `app.py` and `src/eyeguard/report_generator.py`:
- **Warm compress for eyelids:** `Supported` (warm, not hot; 5–10 min; clean cloth every time).
- **Palming:** `Traditional only` (do not press on eyes).
- **Trataka (short version only):** `Traditional only` (30–60s, blink freely; warns classic non-blinking staring worsens dry eye).
- **Cool clean cucumber/cloth rest:** `Traditional only` (closed eyelids only; never put juice in the eye).
- **Netra / Akshi Tarpana:** `Limited` (clinic-only under a qualified Ayurvedic doctor; never at home).
- **Home-made eye drops or washes:** `Avoid at home` (infection risk from non-sterile liquids).

---

## 4. Machine Learning & Self-Training Pipeline

* **Baseline Training (`src/eyeguard/train_baseline.py`):** Exposes reusable `evaluate_and_fit()` using `OneHotEncoder(handle_unknown="ignore")` + `Ridge(alpha=5.0)` evaluated via 5-fold `GroupKFold`.
* **External Storage (`src/eyeguard/storage.py`):** Supports Google Sheets (`gspread` + service account in `st.secrets`) and Supabase REST API (`requests` + `st.secrets`), with automatic local CSV fallback (`data/submissions/submissions.csv`) and warning banner.
* **Retraining Gate (`src/eyeguard/retrain.py`):**
  1. Validates allowed categorical/symptom values, explicit DPDP consent, and deduplicates new submissions.
  2. Triggers automatically after `>= 20` new valid rows since last training (plus startup check on boot).
  3. Includes `nightlight_mode` and raw `Blue-light / computer glasses (no power)` only once `>= 60` valid new rows include them AND every option has `>= 10` rows (until then, blue-light maps to `No` for prediction while saving raw answers).
  4. Quality gate requires candidate CV MAE `< mean baseline MAE` AND `<= current live MAE + 0.15`.
  5. Writes versioned backups (`models/versions/eyeguard_ridge_vN.joblib`), atomically replaces `models/eyeguard_ridge.joblib`, and logs decisions in `models/retrain_log.json`.
* **Admin Panel:** Password-protected via `st.secrets` (`[admin] password`) to inspect/delete submissions, trigger retraining, and roll back model versions.

---

## 5. Privacy & Compliance (India DPDP Act 2023)

* Zero personal identifiers stored (`submitted_at`, consent flag, habit choices, and symptom scores only).
* Camera blink monitoring executes strictly in memory (`src/eyeguard/blink_monitor.py`).
* **Find a Doctor** links (`https://www.practo.com/<city>/<speciality>`) never transmit quiz answers or health telemetry.

---

## 6. Module Inventory

* `app.py` — 8-tab Streamlit UI (`Clinical Risk Assessment`, `Live Blink Diagnostic`, `Habit Diary`, `20-20-20 Timer`, `Vision Gym`, `Care Guide & Remedies`, `Find a Doctor`, `References`) + optional Hindi toggle & Admin sidebar.
* `src/eyeguard/evidence.py` — 12 verified sources, grade definitions, and 6 SVG remedies.
* `src/eyeguard/storage.py` — Google Sheets / Supabase / local CSV submission persistence.
* `src/eyeguard/retrain.py` — Validated self-retraining, quality gate, versioning, and rollback.
* `src/eyeguard/train_baseline.py` — Shared pipeline & 5-fold `GroupKFold` evaluator.
* `src/eyeguard/recommendations.py` — Verified source-linked habit recommendations.
* `src/eyeguard/clinical_pathology.py` — Low/Moderate/High habit tiers, evidence-graded diet, divergence comparison.
* `src/eyeguard/report_generator.py` — Self-contained HTML/Print-to-PDF report with embedded SVGs & references.
* `tests/test_asthenozero.py` — Automated test suite.
