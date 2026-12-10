# AsthenoZero &bull; Precision Ophthalmic Suite v2.5 Pro

**AsthenoZero** is an exploratory digital eye-strain screening, blink-tracking, and eye-care ergonomics suite built with Python, scikit-learn, MediaPipe, and Streamlit.

> **Medical Disclaimer:** Information only. Not a diagnosis or treatment. AsthenoZero does not replace a formal clinical examination by a licensed ophthalmologist or optometrist.

For complete architectural and scientific details, read [DOCUMENTATION.md](file:///d:/Eye-Risk/DOCUMENTATION.md).

---

## Key Features

1. **Clinical Symptom & Habit Risk Assessment (Self-Training Ridge Pipeline)**
   - Estimates an exploratory symptom score (`0–15`) across 5 visual symptom items using a one-hot encoded `Ridge(alpha=5.0)` pipeline (`models/eyeguard_ridge.joblib`).
   - Collects **Nightlight / night mode** usage (`Yes` / `No`) and a third glasses choice (**`Blue-light / computer glasses (no power)`**), storing raw selections while deferring feature inclusion until `>= 60` valid new rows (with `>= 10` rows per option) are collected.
   - Optional DPDP Act 2023-compliant **Contribute my response to improve the model** section storing anonymized habit & symptom answers externally (Google Sheets / Supabase via `st.secrets`, with local CSV fallback warning).
   - Automatic **quality-gated retraining** (`src/eyeguard/retrain.py`) triggers after `>= 20` new valid rows and on startup, replacing the live model atomically only when CV MAE beats the mean baseline and stays within `<= current MAE + 0.15`.
   - Live display of model version, training row count (`N`), last retrain date, and last gate result.

2. **Live Blink Diagnostic Suite (In-Memory Computer Vision)**
   - Opt-in webcam check powered by Google MediaPipe `FaceLandmarker` in `VIDEO` mode without recording or storing video frames.
   - 5-second resting calibration followed by a 60-second reading passage measuring blink rate, full-blink ratio, viewing distance proxy, and ambient contrast.

3. **Evidence-Graded Nutrition & Comfort Indicators**
   - Strictly grounded in 12 verified sources stored in [evidence.py](file:///d:/Eye-Risk/src/eyeguard/evidence.py), with clear evidence grades (**Supported**, **Mixed**, **Limited**, **Traditional only**, **General health**, **Avoid**).
   - Replaces unverified probabilities and supplement doses with Low / Moderate / High habit tiers and transparent trial summaries (including the NIH DREAM trial on omega-3s, 2025 Lopresti & Smith trial on lutein/zeaxanthin, and 2023 Cochrane review on blue-light glasses).

4. **Ayurvedic & Traditional Remedies (Website & Printable Report)**
   - Illustrated with original embedded inline SVG graphics (`Warm compress for eyelids`, `Palming`, short blinked `Trataka`, `Cool clean cucumber/cloth rest`, clinic-only `Netra / Akshi Tarpana`, and unsafe `Home-made eye drops or washes`).
   - Includes step-by-step instructions, safety warnings, evidence grades, and verified source links both on the website and inside the printable HTML/PDF report (`src/eyeguard/report_generator.py`).

5. **Find a Doctor (India Practo & Google Maps)**
   - Dedicated **Find a Doctor** tab allowing selection of Indian cities and speciality (`Ophthalmologist` or `Optometrist`), generating clean Practo links (`https://www.practo.com/<city-lowercase>/<speciality>`) plus a Google Maps backup button—without sending any health data or quiz answers.
   - Displays urgent eye-care red flags (`sudden vision loss`, `eye pain`, `flashes or floaters`, `double vision`, `eye injury`, `red painful eye`).

6. **Habit Diary, 20-20-20 Smart Timer, Vision Gym, References & Hindi Toggle**
   - Private session habit diary with Altair charts, configurable 20-20-20 break timer with Web Audio chimes, gentle Vision Gym break routines, full **References** tab, password-protected **Admin** panel (`st.secrets`), and an optional **English / हिन्दी (Hindi)** toggle.

---

## 1. Quick Start

Run from PowerShell in `D:\Eye-Risk`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Run automated tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

---

## 2. Privacy & Data Protection (India DPDP Act 2023)

- **Zero Camera Storage:** Webcam frames are processed in RAM and immediately discarded.
- **No Personal Identifiers:** Contributed survey rows store only habit categories, nightlight preference, symptom frequency answers, and consent boolean — never name, email, phone number, or user ID.
- **External Storage Configuration:** Configure `[gcp_service_account]` + `[sheets]` or `[supabase]` in `.streamlit/secrets.toml` for persistent cloud storage; otherwise local CSV (`data/submissions/submissions.csv`) is used as fallback with a visible warning.

---

## Author & License

* **Lead Developer & Researcher:** **Akansha Kashyap**
* **LinkedIn:** [Akansha Kashyap on LinkedIn](https://www.linkedin.com/in/akansha-kashyap-b6a32b362)
* **License:** Released under the [MIT License](file:///d:/Eye-Risk/LICENSE). Copyright (c) 2026 Akansha Kashyap.
