"""Database + view tests. Run:  python manage.py test"""
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Choice, Document, Procedure, Question, Requirement, Source, Variant
from catalog.services.engine import prerequisite_chain, resolve_requirements
from core import signals
from core.models import AuditLog, ErrorReport, SearchLog
from dossiers.models import Dossier, DossierItem
from locations.models import Office, Wilaya


def make_catalog():
    cat = Category.objects.create(slug="identity", name_ar="هوية", name_en="Identity", icon="id-card")
    proc = Procedure.objects.create(
        category=cat, slug="biometric-passport", name_ar="جواز السفر", name_en="Passport",
        keywords="باسبور, passeport", official_url="https://example.org/official",
    )
    first = Variant.objects.create(procedure=proc, code="first_time")
    renewal = Variant.objects.create(procedure=proc, code="renewal")
    q_age = Question.objects.create(procedure=proc, key="age", text_ar="العمر", text_en="Age")
    adult = Choice.objects.create(question=q_age, key="adult", label_ar="بالغ", label_en="Adult")
    minor = Choice.objects.create(question=q_age, key="minor", label_ar="قاصر", label_en="Minor")
    birth = Document.objects.create(slug="birth", name_ar="شهادة الميلاد", name_en="Birth certificate")
    photo = Document.objects.create(slug="photo", name_ar="صور", name_en="Photos")
    auth = Document.objects.create(slug="auth", name_ar="رخصة أبوية", name_en="Parental authorization")
    Requirement.objects.create(variant=first, document=birth, priority=3)
    Requirement.objects.create(variant=first, document=photo, priority=1)
    r_auth = Requirement.objects.create(variant=first, document=auth, priority=3)
    r_auth.conditions.add(minor)
    Requirement.objects.create(variant=renewal, document=photo, priority=3)
    return dict(proc=proc, first=first, renewal=renewal, q_age=q_age, adult=adult, minor=minor,
                birth=birth, photo=photo, auth=auth)


class EngineDbTests(TestCase):
    def setUp(self):
        self.c = make_catalog()

    def test_conditions_filter_documents(self):
        c = self.c
        adult_docs = {r.document.slug for r in resolve_requirements(c["first"], {c["q_age"].id: c["adult"].id})}
        minor_docs = {r.document.slug for r in resolve_requirements(c["first"], {c["q_age"].id: c["minor"].id})}
        self.assertEqual(adult_docs, {"birth", "photo"})
        self.assertEqual(minor_docs, {"birth", "photo", "auth"})

    def test_cases_do_not_mix(self):
        docs = {r.document.slug for r in resolve_requirements(self.c["renewal"], {})}
        self.assertEqual(docs, {"photo"})

    def test_prerequisite_chain_is_ordered_and_cycle_safe(self):
        cat = self.c["proc"].category
        a = Procedure.objects.create(category=cat, slug="a", name_ar="أ")
        b = Procedure.objects.create(category=cat, slug="b", name_ar="ب")
        c = Procedure.objects.create(category=cat, slug="c", name_ar="ج")
        c.prerequisites.add(b)
        b.prerequisites.add(a)
        self.assertEqual([p.slug for p in prerequisite_chain(c)], ["a", "b"])
        a.prerequisites.add(c)  # cycle
        self.assertEqual(len(prerequisite_chain(c)), 2)

    def test_bilingual_property_falls_back(self):
        doc = Document.objects.create(slug="only-ar", name_ar="وثيقة")
        from django.utils import translation

        with translation.override("en"):
            self.assertEqual(doc.name, "وثيقة")
        with translation.override("ar"):
            self.assertEqual(self.c["birth"].name, "شهادة الميلاد")


class FlowTests(TestCase):
    def setUp(self):
        self.c = make_catalog()
        self.wilaya = Wilaya.objects.create(code=35, name_ar="بومرداس", name_en="Boumerdès")

    def _start(self, **extra):
        c = self.c
        data = {"variant": c["first"].id, f"q_{c['q_age'].id}": c["minor"].id, "wilaya": self.wilaya.id}
        data.update(extra)
        return self.client.post(reverse("catalog:start", args=[c["proc"].slug]), data)

    def test_public_pages_render(self):
        for name, args in [("core:home", []), ("catalog:procedure_list", []),
                           ("catalog:procedure_detail", ["biometric-passport"]),
                           ("catalog:start", ["biometric-passport"]),
                           ("catalog:compare", ["biometric-passport"]),
                           ("catalog:document_detail", ["birth"]),
                           ("core:about", []), ("assistant:index", []), ("dossiers:list", []),
                           ("core:offline", []), ("accounts:login", []), ("accounts:register", [])]:
            for lang in ("ar", "en"):
                with self.subTest(name=name, lang=lang):
                    self.client.cookies["django_language"] = lang
                    response = self.client.get(reverse(name, args=args))
                    self.assertEqual(response.status_code, 200)

    def test_manifest_and_service_worker(self):
        self.assertEqual(self.client.get(reverse("core:manifest")).status_code, 200)
        self.assertEqual(self.client.get(reverse("core:sw")).status_code, 200)

    def test_wizard_creates_dossier_with_conditional_document(self):
        response = self._start()
        dossier = Dossier.objects.get()
        self.assertRedirects(response, dossier.get_absolute_url())
        self.assertEqual({i.document.slug for i in dossier.items.all()}, {"birth", "photo", "auth"})
        self.assertEqual(dossier.wilaya, self.wilaya)

    def test_wizard_rejects_missing_answer(self):
        c = self.c
        response = self.client.post(reverse("catalog:start", args=[c["proc"].slug]), {"variant": c["first"].id})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Dossier.objects.count(), 0)

    def test_progress_toggle_and_ajax_json(self):
        self._start()
        dossier = Dossier.objects.get()
        item = dossier.items.get(document__slug="birth")  # essential, weight 3 of 7
        url = reverse("dossiers:item", args=[dossier.pk, item.pk])
        response = self.client.post(url, {"toggle": "1"}, headers={"x-requested-with": "XMLHttpRequest"})
        data = response.json()
        self.assertEqual(data["status"], "ready")
        self.assertEqual(data["progress"], 43)  # 3 / (3+3+1)
        self.assertEqual(data["essential_left"], 1)
        response = self.client.post(url, {"toggle": "1"}, headers={"x-requested-with": "XMLHttpRequest"})
        self.assertEqual(response.json()["progress"], 0)

    def test_note_and_expiry_saved(self):
        self._start()
        dossier = Dossier.objects.get()
        item = dossier.items.first()
        self.client.post(reverse("dossiers:item", args=[dossier.pk, item.pk]),
                         {"note": "at the commune", "expiry_date": "2027-03-01"})
        item.refresh_from_db()
        self.assertEqual(item.note, "at the commune")
        self.assertEqual(item.expiry_date, date(2027, 3, 1))
        ics = self.client.get(reverse("dossiers:ics", args=[dossier.pk]))
        self.assertEqual(ics.status_code, 200)
        self.assertIn(b"DTSTART;VALUE=DATE:20270301", ics.content)

    def test_pdf_download(self):
        self._start()
        dossier = Dossier.objects.get()
        response = self.client.get(reverse("dossiers:pdf", args=[dossier.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_other_visitors_cannot_open_my_dossier(self):
        self._start()
        dossier = Dossier.objects.get()
        from django.test import Client

        self.assertEqual(Client().get(dossier.get_absolute_url()).status_code, 404)

    def test_guest_dossiers_move_to_account_on_login(self):
        user = get_user_model().objects.create_user("sami", password="pw-12345-xyz")
        self._start()  # anonymous visitor: the dossier lives in the session
        self.assertIsNone(Dossier.objects.get().user)
        self.client.post(reverse("accounts:login"), {"username": "sami", "password": "pw-12345-xyz"})
        self.assertEqual(Dossier.objects.get().user, user)

    def test_offices_filtered_by_wilaya(self):
        self._start()
        other = Wilaya.objects.create(code=16, name_ar="الجزائر", name_en="Alger")
        Office.objects.create(name_ar="دائرة بومرداس", wilaya=self.wilaya)
        Office.objects.create(name_ar="دائرة الجزائر", wilaya=other)
        dossier = Dossier.objects.get()
        page = self.client.get(dossier.get_absolute_url())
        self.assertContains(page, "دائرة بومرداس")
        self.assertNotContains(page, "دائرة الجزائر")


class SearchAndReportTests(TestCase):
    def setUp(self):
        self.c = make_catalog()

    def test_search_by_synonym_and_typo_and_logging(self):
        response = self.client.get(reverse("core:search"), {"q": "باسبور"})
        self.assertContains(response, "جواز السفر")
        response = self.client.get(reverse("core:search"), {"q": "pasport"})
        self.assertEqual(response.status_code, 200)
        self.client.get(reverse("core:search"), {"q": "zzzzzz"})
        self.assertTrue(SearchLog.objects.filter(normalized="zzzzzz", results_count=0).exists())

    def test_suggest_json(self):
        data = self.client.get(reverse("core:suggest"), {"q": "passeport"}).json()
        self.assertTrue(any(r["url"].endswith("/biometric-passport/") for r in data["results"]))

    def test_error_report_and_honeypot(self):
        self.client.post(reverse("core:report"), {"message": "wrong fee", "page_url": "/procedures/", "procedure": "biometric-passport"})
        self.assertEqual(ErrorReport.objects.count(), 1)
        self.client.post(reverse("core:report"), {"message": "spam", "website": "http://bot"})
        self.assertEqual(ErrorReport.objects.count(), 1)


class StaffTests(TestCase):
    def setUp(self):
        self.c = make_catalog()
        User = get_user_model()
        self.staff = User.objects.create_user("boss", password="pw-12345-xyz", is_staff=True, is_superuser=True)

    def test_dashboard_requires_staff(self):
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.client.login(username="boss", password="pw-12345-xyz")
        self.assertEqual(self.client.get(reverse("core:dashboard")).status_code, 200)

    def test_admin_pages_load(self):
        self.client.login(username="boss", password="pw-12345-xyz")
        variant = self.c["first"]
        for url in [reverse("admin:index"), reverse("admin:catalog_procedure_changelist"),
                    reverse("admin:catalog_variant_change", args=[variant.pk]),
                    reverse("admin:catalog_question_change", args=[self.c["q_age"].pk]),
                    reverse("admin:catalog_requirement_changelist")]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_audit_log_records_changes(self):
        self.client.login(username="boss", password="pw-12345-xyz")
        proc = self.c["proc"]
        proc.name_en = "Biometric passport"
        proc.save()
        log = AuditLog.objects.filter(model_name="Procedure", action="update").first()
        self.assertIsNotNone(log)
        self.assertIn("name_en", log.changes)


class ApiTests(TestCase):
    def setUp(self):
        self.c = make_catalog()

    def test_lists_and_detail(self):
        self.assertEqual(self.client.get("/api/procedures/").status_code, 200)
        self.assertEqual(self.client.get("/api/procedures/biometric-passport/").json()["slug"], "biometric-passport")
        self.assertEqual(self.client.get("/api/documents/").status_code, 200)

    def test_resolve(self):
        c = self.c
        response = self.client.post(
            "/api/resolve/",
            {"variant": c["first"].id, "answers": {str(c["q_age"].id): c["minor"].id}},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 3)


class AssistantTests(TestCase):
    def setUp(self):
        self.c = make_catalog()

    def test_fallback_answer_uses_database_only(self):
        from django.test import override_settings

        with override_settings(ANTHROPIC_API_KEY=""):
            response = self.client.post(
                reverse("assistant:ask"), {"question": "جواز السفر"}, content_type="application/json"
            )
        data = response.json()
        self.assertEqual(data["mode"], "fallback")
        self.assertTrue(data["sources"])

    def test_unknown_question_gets_no_invented_answer(self):
        import json

        response = self.client.post(
            reverse("assistant:ask"), json.dumps({"question": "qqqqqqqqq"}), content_type="application/json"
        )
        self.assertEqual(response.json()["mode"], "none")
