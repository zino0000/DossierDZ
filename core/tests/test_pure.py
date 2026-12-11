"""Tests that need no database: search text helpers, rule engine maths, ICS, PDF.

Run:  python manage.py test core.tests.test_pure     (or: python -m unittest core.tests.test_pure)
"""
import unittest
from datetime import date, datetime, timezone

from catalog.services.engine import requirement_applies, weighted_progress
from core.i18n_strings import STRINGS, tr
from core.textutils import best_score, normalize, score_term, split_keywords
from dossiers.ics import build_ics


class NormalizeTests(unittest.TestCase):
    def test_arabic_variants_and_diacritics(self):
        self.assertEqual(normalize("أَحمد"), normalize("احمد"))
        self.assertEqual(normalize("رخصة السياقة"), normalize("رخصه السياقه"))
        self.assertEqual(normalize("ٱلجزائر"), normalize("الجزائر"))

    def test_latin_accents_and_case(self):
        self.assertEqual(normalize("Carte d'Identité"), "carte d identite")

    def test_arabic_indic_digits(self):
        self.assertEqual(normalize("شهادة ١٢"), normalize("شهادة 12"))

    def test_empty(self):
        self.assertEqual(normalize(None), "")
        self.assertEqual(normalize("  "), "")

    def test_split_keywords(self):
        self.assertEqual(split_keywords("باسبور, passport،جواز\nsafar"), ["باسبور", "passport", "جواز", "safar"])


class SearchScoreTests(unittest.TestCase):
    def test_exact_and_prefix(self):
        self.assertEqual(score_term("permis", "permis"), 1.0)
        self.assertGreaterEqual(score_term("permis", "permis de conduire"), 0.9)

    def test_typo_is_still_found(self):
        self.assertGreaterEqual(score_term("pasport", "passport"), 0.5)
        self.assertGreaterEqual(score_term(normalize("رخصه السياقه"), normalize("رخصة السياقة")), 0.9)

    def test_unrelated_is_rejected(self):
        self.assertLess(score_term("passport", "driving license"), 0.5)

    def test_best_score_over_synonyms(self):
        terms = ["جواز السفر البيومتري", "Biometric passport", "باسبور", "passeport"]
        self.assertGreaterEqual(best_score(normalize("باسبور"), terms), 0.9)
        self.assertGreaterEqual(best_score(normalize("passeport"), terms), 0.9)


class EngineTests(unittest.TestCase):
    def test_no_conditions_always_applies(self):
        self.assertTrue(requirement_applies({}, {}))

    def test_and_across_questions_or_within(self):
        cond = {1: {10, 11}, 2: {20}}
        self.assertTrue(requirement_applies(cond, {1: 10, 2: 20}))
        self.assertTrue(requirement_applies(cond, {1: 11, 2: 20}))
        self.assertFalse(requirement_applies(cond, {1: 12, 2: 20}))
        self.assertFalse(requirement_applies(cond, {1: 10}))  # unanswered question

    def test_weighted_progress(self):
        self.assertEqual(weighted_progress([]), 0)
        self.assertEqual(weighted_progress([(3, True), (3, True)]), 100)
        # essential(3) ready, optional(1) not ready -> 3/4
        self.assertEqual(weighted_progress([(3, True), (1, False)]), 75)
        self.assertEqual(weighted_progress([(3, False), (2, False), (1, False)]), 0)

    def test_essential_weighs_more_than_optional(self):
        only_optional = weighted_progress([(3, False), (1, True)])
        only_essential = weighted_progress([(3, True), (1, False)])
        self.assertLess(only_optional, only_essential)


class IcsTests(unittest.TestCase):
    def test_event_is_well_formed(self):
        text = build_ics(
            [{"uid": "x-1", "summary": "Expires: شهادة, الميلاد; test", "description": "a\nb", "date": date(2027, 1, 31)}],
            now=datetime(2026, 10, 12, 8, 0, tzinfo=timezone.utc),
        )
        self.assertIn("BEGIN:VCALENDAR", text)
        self.assertIn("DTSTART;VALUE=DATE:20270131", text)
        self.assertIn("TRIGGER:-P14D", text)
        self.assertIn("\\,", text)  # comma escaped
        self.assertTrue(text.endswith("END:VCALENDAR\r\n"))
        for line in text.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 76)  # 75 + leading space of folded lines


class StringsTests(unittest.TestCase):
    def test_every_string_has_both_languages(self):
        for key, value in STRINGS.items():
            self.assertTrue(value.get("ar"), key)
            self.assertTrue(value.get("en"), key)

    def test_fallbacks(self):
        self.assertEqual(tr("nav_home", "en"), "Home")
        self.assertEqual(tr("nav_home", "ar"), "الرئيسية")
        self.assertEqual(tr("nav_home", "fr"), "الرئيسية")  # falls back to Arabic
        self.assertEqual(tr("does_not_exist", "en"), "does_not_exist")


class PdfTests(unittest.TestCase):
    def _data(self):
        return {
            "heading": "قائمة الوثائق", "title": "جواز السفر - أول مرة", "subtitle": "آخر مراجعة: 2026-10-12",
            "progress_text": "نسبة التقدم: 1/2 (60%)",
            "headers": ["جاهزة", "الوثيقة", "الأولوية", "العدد", "ملاحظة"],
            "items": [
                {"ready": True, "name": "شهادة الميلاد رقم 12", "priority": "أساسية", "quantity": 1, "note": "الأصل مع نسخة"},
                {"ready": False, "name": "Biometric photos", "priority": "Essential", "quantity": 2, "note": ""},
            ],
            "offices": ["بلدية بومرداس - شارع 1 - 024 00 00 00"],
            "sources": [{"title": "Portal", "url": "https://passeport.interieur.gov.dz/fr/demande"}],
            "disclaimer": "منصة غير رسمية. المرجع النهائي هو الإدارة.",
            "labels": {"offices": "أين تودع الملف؟", "sources": "المصادر", "qr": "امسح الرمز"},
        }

    def test_builds_a_pdf_in_both_directions(self):
        from dossiers.pdf import build_pdf

        for lang in ("ar", "en"):
            pdf = build_pdf(self._data(), lang=lang, qr_url="https://example.org/procedures/biometric-passport/")
            self.assertTrue(pdf.startswith(b"%PDF"), lang)
            self.assertGreater(len(pdf), 2000, lang)


if __name__ == "__main__":
    unittest.main()
