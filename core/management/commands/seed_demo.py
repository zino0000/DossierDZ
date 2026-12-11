"""Starter data: 58 wilayas + 3 example procedures (all marked DRAFT).

Run:  python manage.py seed_demo
It is safe to run twice. Everything here is a starting point to be checked
against official sources, which is why procedures are created as "draft".
"""
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Choice, Document, Procedure, Question, Requirement, Source, Variant
from core import signals
from locations.models import Wilaya

WILAYAS = [
    ("أدرار", "Adrar"), ("الشلف", "Chlef"), ("الأغواط", "Laghouat"), ("أم البواقي", "Oum El Bouaghi"),
    ("باتنة", "Batna"), ("بجاية", "Béjaïa"), ("بسكرة", "Biskra"), ("بشار", "Béchar"),
    ("البليدة", "Blida"), ("البويرة", "Bouira"), ("تمنراست", "Tamanrasset"), ("تبسة", "Tébessa"),
    ("تلمسان", "Tlemcen"), ("تيارت", "Tiaret"), ("تيزي وزو", "Tizi Ouzou"), ("الجزائر", "Alger"),
    ("الجلفة", "Djelfa"), ("جيجل", "Jijel"), ("سطيف", "Sétif"), ("سعيدة", "Saïda"),
    ("سكيكدة", "Skikda"), ("سيدي بلعباس", "Sidi Bel Abbès"), ("عنابة", "Annaba"), ("قالمة", "Guelma"),
    ("قسنطينة", "Constantine"), ("المدية", "Médéa"), ("مستغانم", "Mostaganem"), ("المسيلة", "M'Sila"),
    ("معسكر", "Mascara"), ("ورقلة", "Ouargla"), ("وهران", "Oran"), ("البيض", "El Bayadh"),
    ("إليزي", "Illizi"), ("برج بوعريريج", "Bordj Bou Arréridj"), ("بومرداس", "Boumerdès"),
    ("الطارف", "El Tarf"), ("تندوف", "Tindouf"), ("تيسمسيلت", "Tissemsilt"), ("الوادي", "El Oued"),
    ("خنشلة", "Khenchela"), ("سوق أهراس", "Souk Ahras"), ("تيبازة", "Tipaza"), ("ميلة", "Mila"),
    ("عين الدفلى", "Aïn Defla"), ("النعامة", "Naâma"), ("عين تموشنت", "Aïn Témouchent"),
    ("غرداية", "Ghardaïa"), ("غليزان", "Relizane"), ("تيميمون", "Timimoun"),
    ("برج باجي مختار", "Bordj Badji Mokhtar"), ("أولاد جلال", "Ouled Djellal"), ("بني عباس", "Béni Abbès"),
    ("عين صالح", "In Salah"), ("عين قزام", "In Guezzam"), ("تقرت", "Touggourt"), ("جانت", "Djanet"),
    ("المغير", "El M'Ghair"), ("المنيعة", "El Meniaa"),
]

CATEGORIES = [
    ("identity", "وثائق الهوية", "Identity documents", "id-card", 1),
    ("transport", "النقل", "Transport", "car", 2),
    ("education", "الجامعة والمنح", "University & scholarships", "school", 3),
    ("family", "الحالة المدنية والعائلة", "Civil status & family", "family", 4),
    ("residence", "السكن", "Housing", "home", 5),
    ("work", "العمل", "Work", "work", 6),
]

TODAY = date(2026, 10, 12)  # day the sources below were read

SOURCES = {
    "portal": dict(
        title_ar="بوابة وزارة الداخلية: جواز السفر وبطاقة التعريف البيومترية",
        title_en="Ministry of Interior portal: biometric passport & ID card",
        url="https://passeport.interieur.gov.dz/fr/demande", kind="official", last_verified=None),
    "embassy_ie": dict(
        title_ar="سفارة الجزائر بإيرلندا: بطاقة التعريف البيومترية",
        title_en="Embassy of Algeria in Ireland: biometric ID card",
        url="https://embassyofalgeria.ie/?p=93", kind="consular", last_verified=TODAY),
    "consulate_uk": dict(
        title_ar="قنصلية الجزائر بلندن: جواز السفر البيومتري",
        title_en="Algerian consulate in London: biometric passport",
        url="https://www.algerian-consulate.org.uk/download-forms/2-uncategorised/21-biometric-passport",
        kind="consular", last_verified=TODAY),
    "blog_license": dict(
        title_ar="jobs4dz: ملف رخصة السياقة (مدونة غير رسمية)",
        title_en="jobs4dz: driving license file (unofficial blog)",
        url="https://www.jobs4dz.com/?p=9875", kind="unofficial", last_verified=TODAY),
}

# slug: (name_ar, name_en, where_ar, keywords)
DOCUMENTS = {
    "application-form": ("استمارة الطلب", "Application form", "تُملأ عبر البوابة الرسمية أو لدى المصلحة المختصة.", "formulaire, demande, استمارة"),
    "birth-certificate-12": ("شهادة الميلاد رقم 12 (الخاصة)", "Birth certificate extract n°12", "مصلحة الحالة المدنية ببلدية مكان الميلاد.", "extrait de naissance, 12s, شهادة ميلاد, ميلاد"),
    "national-id-card": ("بطاقة التعريف الوطنية", "National ID card", "", "carte d'identité, CNI, هوية"),
    "old-id-card": ("بطاقة التعريف السابقة", "Previous ID card", "", "ancienne carte"),
    "biometric-photos": ("صور بيومترية", "Biometric photos", "عند مصور معتمد، وفق المقاييس المطلوبة.", "photos, صور, تصوير"),
    "fiscal-stamp": ("الطابع الجبائي", "Fiscal stamp", "من الجهات المخوّلة بيعه (راجع المصدر الرسمي).", "timbre fiscal, طابع, طابع جبائي"),
    "residence-certificate": ("شهادة الإقامة", "Residence certificate", "مصلحة الحالة المدنية ببلدية الإقامة.", "certificat de résidence, إقامة"),
    "nationality-certificate": ("شهادة الجنسية", "Nationality certificate", "المحكمة المختصة.", "certificat de nationalité, جنسية"),
    "blood-type-card": ("بطاقة فصيلة الدم", "Blood type card", "مخبر تحاليل أو مؤسسة صحية.", "groupe sanguin, فصيلة الدم"),
    "school-certificate": ("شهادة مدرسية أو جامعية", "School or university certificate", "المؤسسة التعليمية.", "شهادة تمدرس, certificat de scolarité"),
    "work-certificate": ("شهادة عمل", "Work certificate", "جهة العمل.", "attestation de travail, عمل"),
    "parental-authorization": ("رخصة أبوية", "Parental authorization", "تُمضى لدى مصلحة الحالة المدنية.", "autorisation parentale, قاصر"),
    "old-passport": ("جواز السفر السابق", "Previous passport", "", "ancien passeport"),
    "loss-declaration": ("تصريح بالضياع أو السرقة", "Declaration of loss or theft", "مصالح الشرطة أو الدرك الوطني.", "déclaration de perte, ضياع, سرقة"),
    "medical-general": ("شهادة طبية عامة", "General medical certificate", "طبيب عام.", "certificat médical, طبية"),
    "medical-chest": ("شهادة طبية صدرية", "Chest medical certificate", "طبيب مختص في أمراض الصدر.", "certificat pulmonaire, صدرية"),
    "old-license": ("رخصة السياقة السابقة", "Previous driving license", "", "ancien permis"),
    "name-change-proof": ("وثيقة تثبت تغيير المعلومات", "Proof of the change", "حكم قضائي أو عقد زواج أو وثيقة مدنية حسب الحالة.", "changement, تغيير, تصحيح"),
}
DOC_VALIDITY = {}
DOC_REQUIRES = {
    "residence-certificate": ["national-id-card"],
    "parental-authorization": ["national-id-card"],
}

E, R, O = 3, 2, 1  # essential, recommended, optional


def _req(doc, prio=E, qty=1, note="", cond=None):
    return dict(doc=doc, prio=prio, qty=qty, note=note, cond=cond or {})


PROCEDURES = [
    dict(
        slug="biometric-passport", category="identity", order=1,
        name=("جواز السفر البيومتري", "Biometric passport"),
        summary=("وثيقة السفر البيومترية للمواطن الجزائري. اختر حالتك لتعرف الوثائق المطلوبة.",
                 "The biometric travel document for Algerian citizens. Choose your case to see the required documents."),
        where=("يُودع الملف لدى المصلحة المختصة (البلدية أو الدائرة). تأكد من البوابة الرسمية أو من الإدارة.",
               "The file is submitted to the competent service (commune or daïra). Check the official portal or the administration."),
        official_url="https://passeport.interieur.gov.dz/fr/demande",
        keywords="passeport, passport, باسبور, جواز, جواز سفر, سفر",
        sources=["portal", "consulate_uk"],
        questions=[
            dict(key="age", text=("الفئة العمرية", "Age group"), variants="all",
                 choices=[("adult", "بالغ", "Adult"), ("minor", "قاصر", "Minor")]),
            dict(key="occupation", text=("الوضعية الحالية", "Current situation"), variants="all",
                 choices=[("student", "طالب / متمدرس", "Student / pupil"), ("employee", "عامل", "Employee"), ("other", "أخرى", "Other")]),
        ],
        variants=[
            dict(code="first_time", steps=("سجّل طلبك مسبقاً عبر البوابة الرسمية.\nجهّز الوثائق حسب القائمة.\nأودع الملف واحتفظ بوصل الإيداع.",
                                           "Pre-register on the official portal.\nPrepare the documents from the checklist.\nSubmit the file and keep the receipt."),
                 requirements=[
                     _req("application-form", note=("التسجيل المسبق عبر البوابة الرسمية", "Pre-registration on the official portal")),
                     _req("birth-certificate-12"), _req("national-id-card", note=("الأصل مع نسخة", "Original and copy")),
                     _req("biometric-photos", qty=2, note=("العدد حسب الإدارة", "Number set by the administration")),
                     _req("fiscal-stamp"),
                     _req("residence-certificate", R, note=("قد لا تُطلب، تحقق", "May not be required, check")),
                     _req("nationality-certificate", R, note=("قد لا تُطلب إذا كانت لديك بطاقة بيومترية", "May not be required with a biometric ID card")),
                     _req("blood-type-card", R),
                     _req("school-certificate", E, cond={"occupation": ["student"]}),
                     _req("work-certificate", E, cond={"occupation": ["employee"]}),
                     _req("parental-authorization", E, cond={"age": ["minor"]}),
                 ]),
            dict(code="renewal", steps=("سجّل طلب التجديد مسبقاً.\nجهّز الوثائق.\nأودع الملف مع الجواز القديم.",
                                        "Pre-register the renewal.\nPrepare the documents.\nSubmit the file with the old passport."),
                 requirements=[
                     _req("application-form"), _req("old-passport"), _req("national-id-card"),
                     _req("biometric-photos", qty=2), _req("fiscal-stamp"),
                     _req("birth-certificate-12", R),
                     _req("school-certificate", R, cond={"occupation": ["student"]}),
                     _req("work-certificate", R, cond={"occupation": ["employee"]}),
                     _req("parental-authorization", E, cond={"age": ["minor"]}),
                 ]),
            dict(code="lost", requirements=[
                     _req("application-form"), _req("loss-declaration"), _req("national-id-card"),
                     _req("birth-certificate-12"), _req("biometric-photos", qty=2), _req("fiscal-stamp"),
                     _req("parental-authorization", E, cond={"age": ["minor"]}),
                 ]),
        ],
    ),
    dict(
        slug="biometric-id-card", category="identity", order=2,
        name=("بطاقة التعريف الوطنية البيومترية", "Biometric national ID card"),
        summary=("بطاقة الهوية البيومترية. الوثائق تختلف بين أول مرة والتجديد والضياع وتغيير المعلومات.",
                 "The biometric ID card. Documents differ between first time, renewal, loss and change of information."),
        where=("يُودع الملف لدى مصالح الحالة المدنية المختصة. تأكد من البوابة الرسمية أو من الإدارة.",
               "The file is submitted to the competent civil status service. Check the official portal or the administration."),
        official_url="https://passeport.interieur.gov.dz/fr/demande",
        keywords="carte d'identité, CNIBE, CNI, بطاقة, هوية, بطاقة التعريف, بطاقة وطنية",
        sources=["portal", "embassy_ie"],
        questions=[
            dict(key="age", text=("الفئة العمرية", "Age group"), variants="all",
                 choices=[("adult", "بالغ", "Adult"), ("minor", "قاصر", "Minor")]),
        ],
        variants=[
            dict(code="first_time", requirements=[
                     _req("application-form"), _req("birth-certificate-12"), _req("biometric-photos", qty=2),
                     _req("residence-certificate", R), _req("nationality-certificate", R), _req("blood-type-card", R),
                     _req("parental-authorization", E, cond={"age": ["minor"]})]),
            dict(code="renewal", requirements=[
                     _req("application-form"), _req("old-id-card"), _req("biometric-photos", qty=2),
                     _req("residence-certificate", R)]),
            dict(code="lost", requirements=[
                     _req("application-form"), _req("loss-declaration"), _req("birth-certificate-12"),
                     _req("biometric-photos", qty=2)]),
            dict(code="update", requirements=[
                     _req("application-form"), _req("old-id-card"), _req("name-change-proof"),
                     _req("birth-certificate-12"), _req("biometric-photos", qty=2)]),
        ],
    ),
    dict(
        slug="driving-license", category="transport", order=1,
        name=("رخصة السياقة", "Driving license"),
        summary=("رخصة السياقة (مؤقتة ثم نهائية). المعلومات مأخوذة من مصدر غير رسمي وتحتاج للتحقق.",
                 "Driving license (provisional then final). Information comes from an unofficial source and must be verified."),
        where=("لدى الدائرة التابع لها مكان إقامتك (يلزم التحقق من الإدارة).",
               "At the daïra covering your place of residence (to be verified with the administration)."),
        official_url="",
        keywords="permis, permis de conduire, رخصة, رخصة سياقة, سياقة, رخصة السياقة",
        sources=["blog_license"],
        questions=[
            dict(key="address_changed", text=("هل تغيّر عنوان إقامتك؟", "Has your address changed?"),
                 variants=["final", "renewal", "lost"],
                 choices=[("yes", "نعم", "Yes"), ("no", "لا", "No")]),
        ],
        variants=[
            dict(code="first_time", fee=("الطابع الجبائي: 500 دج (مصدر غير رسمي، يلزم التحقق)", "Fiscal stamp: 500 DA (unofficial source, verify)"),
                 notes=("الرخصة الأولى مؤقتة (سنتان حسب مصدر غير رسمي).", "The first license is provisional (2 years per an unofficial source)."),
                 requirements=[
                     _req("application-form"), _req("residence-certificate"), _req("medical-general"),
                     _req("medical-chest"), _req("blood-type-card", note=("نسخة", "Copy")),
                     _req("biometric-photos", qty=3), _req("fiscal-stamp")]),
            dict(code="final", fee=("الطابع الجبائي: 500 دج (مصدر غير رسمي، يلزم التحقق)", "Fiscal stamp: 500 DA (unofficial source, verify)"),
                 notes=("للحصول على الرخصة النهائية بعد المؤقتة.", "To get the final license after the provisional one."),
                 requirements=[
                     _req("old-license"), _req("medical-general"), _req("medical-chest"),
                     _req("biometric-photos", qty=3), _req("fiscal-stamp"),
                     _req("residence-certificate", E, note=("فقط إذا تغيّر العنوان", "Only if the address changed"), cond={"address_changed": ["yes"]})]),
            dict(code="renewal", fee=("الطابع الجبائي: 200 دج (مصدر غير رسمي، يلزم التحقق)", "Fiscal stamp: 200 DA (unofficial source, verify)"),
                 requirements=[
                     _req("old-license"), _req("medical-general"), _req("medical-chest"),
                     _req("biometric-photos", qty=3), _req("fiscal-stamp"),
                     _req("residence-certificate", E, note=("فقط إذا تغيّر العنوان", "Only if the address changed"), cond={"address_changed": ["yes"]})]),
            dict(code="lost", requirements=[
                     _req("loss-declaration"), _req("medical-general"), _req("medical-chest"),
                     _req("biometric-photos", qty=3), _req("fiscal-stamp"),
                     _req("residence-certificate", E, cond={"address_changed": ["yes"]})]),
        ],
    ),
]


class Command(BaseCommand):
    help = "Create starter data (wilayas, categories, sources, 3 draft procedures)."

    @transaction.atomic
    def handle(self, *args, **options):
        signals.AUDIT_ENABLED = False
        try:
            self._seed()
        finally:
            signals.AUDIT_ENABLED = True
        self.stdout.write(self.style.SUCCESS(
            "Done: %d wilayas, %d procedures, %d documents." % (Wilaya.objects.count(), Procedure.objects.count(), Document.objects.count())))
        self.stdout.write("All procedures are DRAFT: verify them in the admin, then use 'Mark as verified today'.")

    def _seed(self):
        for i, (ar, en) in enumerate(WILAYAS, start=1):
            Wilaya.objects.update_or_create(code=i, defaults={"name_ar": ar, "name_en": en})

        cats = {}
        for slug, ar, en, icon, order in CATEGORIES:
            cats[slug], _ = Category.objects.update_or_create(
                slug=slug, defaults={"name_ar": ar, "name_en": en, "icon": icon, "order": order})

        sources = {}
        for key, data in SOURCES.items():
            sources[key], _ = Source.objects.update_or_create(url=data["url"], defaults=data)

        docs = {}
        for slug, (ar, en, where, kw) in DOCUMENTS.items():
            docs[slug], _ = Document.objects.update_or_create(
                slug=slug, defaults={"name_ar": ar, "name_en": en, "where_ar": where, "keywords": kw})
        for slug, reqs in DOC_REQUIRES.items():
            docs[slug].requires.set([docs[r] for r in reqs])

        for p in PROCEDURES:
            proc, _ = Procedure.objects.update_or_create(
                slug=p["slug"],
                defaults={
                    "category": cats[p["category"]], "name_ar": p["name"][0], "name_en": p["name"][1],
                    "summary_ar": p["summary"][0], "summary_en": p["summary"][1],
                    "where_ar": p["where"][0], "where_en": p["where"][1],
                    "official_url": p["official_url"], "keywords": p["keywords"],
                    "status": Procedure.Status.DRAFT, "last_verified": None, "order": p["order"],
                },
            )
            proc.sources.set([sources[s] for s in p["sources"]])

            variants = {}
            for i, v in enumerate(p["variants"]):
                steps = v.get("steps", ("", ""))
                fee = v.get("fee", ("", ""))
                notes = v.get("notes", ("", ""))
                variants[v["code"]], _ = Variant.objects.update_or_create(
                    procedure=proc, code=v["code"],
                    defaults={"order": i, "steps_ar": steps[0], "steps_en": steps[1],
                              "fee_ar": fee[0], "fee_en": fee[1], "notes_ar": notes[0], "notes_en": notes[1]},
                )

            choices = {}  # (question key, choice key) -> Choice
            for i, q in enumerate(p["questions"]):
                question, _ = Question.objects.update_or_create(
                    procedure=proc, key=q["key"], defaults={"text_ar": q["text"][0], "text_en": q["text"][1], "order": i})
                if q["variants"] == "all":
                    question.variants.clear()
                else:
                    question.variants.set([variants[c] for c in q["variants"]])
                for j, (ck, ar, en) in enumerate(q["choices"]):
                    choices[(q["key"], ck)], _ = Choice.objects.update_or_create(
                        question=question, key=ck, defaults={"label_ar": ar, "label_en": en, "order": j})

            for v in p["variants"]:
                variant = variants[v["code"]]
                variant.requirements.all().delete()
                for order, r in enumerate(v["requirements"]):
                    note = r["note"] if r["note"] else ("", "")
                    req = Requirement.objects.create(
                        variant=variant, document=docs[r["doc"]], priority=r["prio"], quantity=r["qty"],
                        note_ar=note[0], note_en=note[1], order=order)
                    req.conditions.set([choices[(qk, ck)] for qk, cks in r["cond"].items() for ck in cks])
                    # only sources that were actually read; the official portal stays a
                    # procedure-level link until someone verifies each rule against it
                    req.sources.set([sources[s] for s in p["sources"] if SOURCES[s]["kind"] != "official"])
