"""Automated verification suite for AsthenoZero."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from app import build_practo_url  # noqa: E402
from eyeguard.evidence import AYURVEDIC_REMEDIES, MEDICAL_DISCLAIMER, VERIFIED_SOURCES  # noqa: E402
from eyeguard.recommendations import analyze_risk_factors  # noqa: E402
from eyeguard.report_generator import generate_clinical_html_report  # noqa: E402
from eyeguard.retrain import (  # noqa: E402
    BLUE_LIGHT_OPTION,
    determine_feature_expansion,
    load_retrain_log,
    maybe_retrain_model,
    rollback_model_version,
    validate_and_clean_submissions,
)
from eyeguard.storage import append_submission, load_submissions  # noqa: E402


def _make_valid_submission_rows(n: int, *, include_blue_light: bool = True) -> pd.DataFrame:
    rows = []
    ages = ["19-24", "25-34", "35-45"]
    screens = ["4-6 hours", "6-8 hours", "More than 8 hours"]
    sleeps = ["5-6 hours", "6-7 hours", "7-8 hours"]
    breaks = ["0", "1-2", "2-3"]
    devices = ["Phone", "Laptop / PC", "All roughly equal"]
    visions = ["No", "Yes", BLUE_LIGHT_OPTION] if include_blue_light else ["No", "Yes"]
    nightlights = ["Yes", "No"]
    syms = ["Never", "Sometimes", "Often", "Always"]

    for i in range(n):
        s1 = syms[i % 4]
        s2 = syms[(i + 1) % 4]
        s3 = syms[(i // 2) % 4]
        s4 = syms[(i // 3) % 4]
        s5 = syms[(i + 2) % 4]
        rows.append(
            {
                "submitted_at": f"2026-12-10T10:{i // 60:02d}:{i % 60:02d}+00:00",
                "consent_dpdp": True,
                "age_group": ages[i % len(ages)],
                "screen_time_category": screens[(i // 3) % len(screens)],
                "sleep_category": sleeps[(i // 2) % len(sleeps)],
                "breaks_per_hour_category": breaks[(i // 4) % len(breaks)],
                "primary_device": devices[(i // 5) % len(devices)],
                "vision_correction": visions[i % len(visions)],
                "nightlight_mode": nightlights[i % len(nightlights)],
                "symptom_eye_strain": s1,
                "symptom_headache": s2,
                "symptom_blurred_vision": s3,
                "symptom_dry_eyes": s4,
                "symptom_difficulty_focusing": s5,
                "exploratory_symptom_score": 0,  # recalculated by validator
            }
        )
    return pd.DataFrame(rows)


class AsthenoZeroTestSuite(unittest.TestCase):
    def test_old_model_loads_and_predicts(self) -> None:
        model_path = PROJECT_ROOT / "models" / "eyeguard_ridge.joblib"
        self.assertTrue(model_path.exists())
        artifact = joblib.load(model_path)
        self.assertIn("model", artifact)
        self.assertIn("features", artifact)
        self.assertIn("cv_metrics", artifact)

        sample = pd.DataFrame(
            {
                "age_group": ["19-24"],
                "screen_time_category": ["6-8 hours"],
                "sleep_category": ["6-7 hours"],
                "breaks_per_hour_category": ["1-2"],
                "primary_device": ["Laptop / PC"],
                "vision_correction": ["No"],
            }
        )
        pred = float(artifact["model"].predict(sample)[0])
        self.assertGreaterEqual(pred, -5.0)
        self.assertLessEqual(pred, 20.0)

    def test_practo_url_builder_and_privacy(self) -> None:
        self.assertEqual(
            build_practo_url("Delhi", "Ophthalmologist (eye doctor)"),
            "https://www.practo.com/delhi/ophthalmologist",
        )
        self.assertEqual(
            build_practo_url("New Delhi", "Optometrist (eye test / glasses)"),
            "https://www.practo.com/new-delhi/optometrist",
        )
        self.assertEqual(
            build_practo_url("", "Ophthalmologist (eye doctor)"),
            "https://www.practo.com/",
        )
        self.assertEqual(
            build_practo_url("Select a city...", "Ophthalmologist (eye doctor)"),
            "https://www.practo.com/",
        )

    def test_evidence_and_remedies_integrity(self) -> None:
        self.assertEqual(len(VERIFIED_SOURCES), 12)
        remedy_grades = {r["id"]: r["grade"] for r in AYURVEDIC_REMEDIES}
        self.assertEqual(remedy_grades["warm_compress"], "Supported")
        self.assertEqual(remedy_grades["palming"], "Traditional only")
        self.assertEqual(remedy_grades["trataka_short"], "Traditional only")
        self.assertEqual(remedy_grades["cool_cloth_rest"], "Traditional only")
        self.assertEqual(remedy_grades["netra_tarpana"], "Limited")
        self.assertEqual(remedy_grades["avoid_homemade_drops"], "Avoid at home")

        for rem in AYURVEDIC_REMEDIES:
            self.assertIn("<svg", rem["svg_illustration"])
            for sid in rem["source_ids"]:
                self.assertIn(sid, VERIFIED_SOURCES)

    def test_report_contains_remedies_references_and_no_unsupported_claims(self) -> None:
        habit = {
            "age_group": "19-24",
            "screen_time_category": "6-8 hours",
            "sleep_category": "5-6 hours",
            "breaks_per_hour_category": "1-2",
            "primary_device": "Laptop / PC",
            "vision_correction": BLUE_LIGHT_OPTION,
            "nightlight_mode": "Yes",
            "wears_contact_lenses": False,
        }
        analysis = analyze_risk_factors(
            age_group=habit["age_group"],
            screen_time=habit["screen_time_category"],
            sleep=habit["sleep_category"],
            breaks=habit["breaks_per_hour_category"],
            device=habit["primary_device"],
            vision_correction=habit["vision_correction"],
            estimated_score=6.2,
            nightlight_mode="Yes",
        )
        html = generate_clinical_html_report(
            habit_data=habit,
            risk_analysis=analysis,
            blink_data=None,
            model_status={"version": 1, "training_rows": 139, "last_retrain_date": "Initial baseline"},
        )

        self.assertIn("Ayurvedic &amp; Traditional Remedies", html)
        self.assertIn("References &amp; Evidence Summary", html)
        self.assertIn("<svg", html)
        self.assertIn(MEDICAL_DISCLAIMER, html)
        self.assertIn(BLUE_LIGHT_OPTION, html)
        self.assertIn("Nightlight / Night Mode Used", html)
        self.assertIn("DREAM", html)
        self.assertIn("Cochrane", html)

        # Ensure removed unsupported claims are absent
        for forbidden in ["1,200 mg", "filters 90%", "Magnesium Glycinate", "1.5% dehydration", "5-Year Eye Twin"]:
            self.assertNotIn(forbidden, html)

    def test_app_boots_and_submits_with_new_options_and_consent(self) -> None:
        from streamlit.testing.v1 import AppTest

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_subs = Path(tmpdir) / "submissions.csv"
            with patch("eyeguard.storage.LOCAL_SUBMISSIONS_PATH", tmp_subs):
                at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=30)
                at.run()
                self.assertFalse(at.exception, f"App startup raised exception: {at.exception}")

                # Check tab count includes Find a Doctor and References
                self.assertGreaterEqual(len(at.tabs), 8)

                # Submit WITHOUT consent -> should NOT save anything to storage
                submit_btns = [btn for btn in at.button if "Compute Clinical Assessment" in btn.label]
                self.assertEqual(len(submit_btns), 1)
                submit_btns[0].click().run()
                self.assertFalse(at.exception)
                self.assertFalse(tmp_subs.exists(), "Unconsented submission must not write to storage.")

                # Update vision correction to Blue-light option, nightlight to Yes, and tick consent
                vision_boxes = [sb for sb in at.selectbox if sb.label == "Do you wear glasses?"]
                self.assertEqual(len(vision_boxes), 1)
                vision_boxes[0].set_value(BLUE_LIGHT_OPTION)

                nl_boxes = [
                    sb
                    for sb in at.selectbox
                    if "Nightlight / night mode" in sb.label
                ]
                self.assertEqual(len(nl_boxes), 1)
                nl_boxes[0].set_value("Yes")

                consent_boxes = [
                    cb
                    for cb in at.checkbox
                    if "DPDP Act 2023" in cb.label
                ]
                self.assertEqual(len(consent_boxes), 1)
                consent_boxes[0].set_value(True)

                # Submit form with consent
                submit_btns = [btn for btn in at.button if "Compute Clinical Assessment" in btn.label]
                submit_btns[0].click().run()

                self.assertFalse(at.exception, f"Form submit raised exception: {at.exception}")
                self.assertTrue(tmp_subs.exists(), "Consented submission should be saved to storage.")
                saved = pd.read_csv(tmp_subs)
                self.assertEqual(len(saved), 1)
                self.assertEqual(saved.iloc[0]["vision_correction"], BLUE_LIGHT_OPTION)
                self.assertEqual(saved.iloc[0]["nightlight_mode"], "Yes")

                # Test Hindi language toggle & Find a Doctor city selection cleanly
                lang_radios = [r for r in at.sidebar.radio if "Language" in r.label]
                self.assertEqual(len(lang_radios), 1)
                lang_radios[0].set_value("हिन्दी (Hindi)").run()
                self.assertFalse(at.exception)

                city_boxes = [sb for sb in at.selectbox if "Select City (India)" in sb.label]
                self.assertEqual(len(city_boxes), 1)
                city_boxes[0].set_value("Delhi").run()
                self.assertFalse(at.exception)

    def test_retrain_validation_expansion_gate_accept_reject_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            model_path = tmp / "eyeguard_ridge.joblib"
            versions_dir = tmp / "versions"
            log_path = tmp / "retrain_log.json"
            shutil.copy2(PROJECT_ROOT / "models" / "eyeguard_ridge.joblib", model_path)

            # 1. Validation drops bad values, unconsented rows, and duplicates
            raw = _make_valid_submission_rows(5)
            raw.loc[1, "consent_dpdp"] = False  # unconsented -> drop
            raw.loc[2, "age_group"] = "999"  # invalid -> drop
            dup_row = raw.iloc[[0]].copy()
            raw = pd.concat([raw, dup_row], ignore_index=True)
            cleaned = validate_and_clean_submissions(raw)
            self.assertEqual(len(cleaned), 3)

            # 2. Fewer than 20 rows -> skipped
            small_subs = _make_valid_submission_rows(19)
            skip_res = maybe_retrain_model(
                submissions_df=small_subs,
                model_path=model_path,
                versions_dir=versions_dir,
                log_path=log_path,
            )
            self.assertEqual(skip_res["status"], "skipped")

            # 3. Feature expansion gate requires >=60 rows and >=10 per option
            subs_59 = _make_valid_submission_rows(59, include_blue_light=True)
            self.assertEqual(determine_feature_expansion(validate_and_clean_submissions(subs_59)), (False, False))

            subs_65 = _make_valid_submission_rows(65, include_blue_light=True)
            self.assertEqual(
                determine_feature_expansion(validate_and_clean_submissions(subs_65)),
                (True, True),
            )

            # 4. Quality gate REJECTS bad model (> +0.15 MAE regression or worse than baseline)
            subs_25 = _make_valid_submission_rows(25, include_blue_light=True)

            def bad_evaluator(combined_df, feature_columns, target_column):
                from eyeguard.train_baseline import evaluate_and_fit

                real = evaluate_and_fit(combined_df, feature_columns, target_column, compute_importance=False)
                # Force degraded Ridge MAE worse than baseline and current + 0.15
                real["metrics_by_model"]["Mean baseline"]["mae_mean"] = 2.60
                real["metrics_by_model"]["Ridge regression"]["mae_mean"] = 2.95
                return real

            rej_res = maybe_retrain_model(
                submissions_df=subs_25,
                model_path=model_path,
                versions_dir=versions_dir,
                log_path=log_path,
                evaluator=bad_evaluator,
            )
            self.assertEqual(rej_res["status"], "rejected")
            live_after_reject = joblib.load(model_path)
            self.assertEqual(int(live_after_reject.get("version", 1)), 1)

            # 5. Quality gate ACCEPTS good model, versions v2, updates live model, and rollback restores v1
            acc_res = maybe_retrain_model(
                submissions_df=subs_25,
                model_path=model_path,
                versions_dir=versions_dir,
                log_path=log_path,
            )
            self.assertEqual(acc_res["status"], "accepted")
            self.assertEqual(acc_res["version"], 2)
            live_after_accept = joblib.load(model_path)
            self.assertEqual(int(live_after_accept["version"]), 2)
            self.assertEqual(int(live_after_accept["training_rows"]), 139 + len(validate_and_clean_submissions(subs_25)))
            self.assertTrue((versions_dir / "eyeguard_ridge_v1.joblib").exists())
            self.assertTrue((versions_dir / "eyeguard_ridge_v2.joblib").exists())

            logs = load_retrain_log(log_path)
            self.assertEqual([entry["decision"] for entry in logs], ["rejected", "accepted"])

            # Rollback to v1
            rb_ok, _ = rollback_model_version(
                1,
                model_path=model_path,
                versions_dir=versions_dir,
                log_path=log_path,
            )
            self.assertTrue(rb_ok)
            restored = joblib.load(model_path)
            self.assertEqual(int(restored.get("version", 1)), 1)

    def test_local_submission_storage_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "subs.csv"
            row = _make_valid_submission_rows(1).iloc[0].to_dict()
            ok, backend, is_fb, _ = append_submission(row, local_path=csv_path)
            self.assertTrue(ok)
            self.assertTrue(is_fb)
            self.assertIn("Local CSV", backend)
            loaded, _, _, _ = load_submissions(local_path=csv_path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded.iloc[0]["nightlight_mode"], row["nightlight_mode"])


if __name__ == "__main__":
    unittest.main()
