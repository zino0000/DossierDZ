"""UI strings (Arabic / English). Edit here to change any text of the interface.

To add French later: add an "fr" entry to the strings and ("fr", "Français")
to LANGUAGES in settings.py. tr() falls back to Arabic, then to English.
"""

STRINGS = {
    # --- navigation -------------------------------------------------
    "nav_home": {"ar": "الرئيسية", "en": "Home"},
    "nav_procedures": {"ar": "الإجراءات", "en": "Procedures"},
    "nav_search": {"ar": "بحث", "en": "Search"},
    "nav_dossiers": {"ar": "ملفاتي", "en": "My dossiers"},
    "nav_assistant": {"ar": "المساعد", "en": "Assistant"},
    "nav_about": {"ar": "عن المنصة", "en": "About"},
    "nav_dashboard": {"ar": "لوحة الإحصائيات", "en": "Dashboard"},
    "nav_admin": {"ar": "الإدارة", "en": "Admin"},
    "nav_login": {"ar": "دخول", "en": "Log in"},
    "nav_register": {"ar": "إنشاء حساب", "en": "Sign up"},
    "nav_logout": {"ar": "خروج", "en": "Log out"},
    "theme_toggle": {"ar": "تبديل الوضع الليلي / العادي", "en": "Toggle dark / light mode"},
    "lang_switch": {"ar": "Switch to English", "en": "التبديل إلى العربية"},

    # --- home -------------------------------------------------------
    "home_title": {"ar": "حضّر ملفك الإداري بدون نقص", "en": "Prepare your administrative file, nothing missing"},
    "home_subtitle": {
        "ar": "اختر الإجراء، جاوب على أسئلة بسيطة، ونعطيك قائمة الوثائق المطلوبة حسب حالتك مع المصدر الرسمي.",
        "en": "Pick a procedure, answer a few simple questions, and get the documents you need for your situation, with the official source.",
    },
    "search_placeholder": {"ar": "ابحث: جواز السفر، رخصة السياقة، شهادة الميلاد…", "en": "Search: passport, driving license, birth certificate…"},
    "search_btn": {"ar": "بحث", "en": "Search"},
    "search_examples": {"ar": "يقبل الدارجة وأخطاء الكتابة، مثلاً: باسبور، permis", "en": "Typos and local spellings are fine, e.g. pasport, permis"},
    "browse_categories": {"ar": "التصنيفات", "en": "Categories"},
    "procedures_count": {"ar": "إجراءات", "en": "procedures"},
    "popular": {"ar": "الأكثر طلباً", "en": "Most requested"},
    "how_title": {"ar": "كيف تعمل المنصة؟", "en": "How does it work?"},
    "how_1_t": {"ar": "اختر الإجراء", "en": "Choose the procedure"},
    "how_1_d": {"ar": "جواز سفر، بطاقة تعريف، رخصة سياقة…", "en": "Passport, ID card, driving license…"},
    "how_2_t": {"ar": "جاوب على أسئلة بسيطة", "en": "Answer simple questions"},
    "how_2_d": {"ar": "أول مرة أو تجديد، بالغ أو قاصر، طالب أو عامل…", "en": "First time or renewal, adult or minor, student or employee…"},
    "how_3_t": {"ar": "استلم ملفك", "en": "Get your file"},
    "how_3_d": {"ar": "قائمة وثائق، تتبّع للتقدم، PDF، وأين تودع الملف.", "en": "A checklist, progress tracking, a PDF and where to submit."},
    "ask_assistant": {"ar": "اسأل المساعد", "en": "Ask the assistant"},

    # --- disclaimers / about ---------------------------------------
    "disclaimer_short": {
        "ar": "منصة غير رسمية وغير تابعة لأي إدارة. المرجع النهائي هو الإدارة المعنية.",
        "en": "Unofficial platform, not affiliated with any administration. The administration has the final word.",
    },
    "disclaimer_full": {
        "ar": "DossierDZ منصة إرشادية غير رسمية وغير تابعة لأي إدارة أو وزارة. الوثائق والرسوم والآجال قد تتغير، وتاريخ آخر مراجعة ظاهر لكل إجراء. تأكد دائماً من المصدر الرسمي أو من الإدارة المعنية قبل إيداع ملفك.",
        "en": "DossierDZ is an unofficial guide, not affiliated with any administration or ministry. Documents, fees and deadlines may change, and each procedure shows its last review date. Always check the official source or the administration before submitting your file.",
    },
    "about_title": {"ar": "عن المنصة", "en": "About the platform"},
    "about_p1": {
        "ar": "DossierDZ تساعد المواطن على معرفة الوثائق المطلوبة لأي إجراء إداري حسب حالته الشخصية، وتوجّهه إلى المصدر الرسمي.",
        "en": "DossierDZ helps citizens find which documents they need for an administrative procedure, based on their own situation, and points them to the official source.",
    },
    "about_p2": {
        "ar": "تعتمد المنصة على محرك قواعد: كل إجراء له حالات (أول مرة، تجديد، ضياع…) وأسئلة، وكل وثيقة مرتبطة بشروطها وبمصدرها.",
        "en": "The platform runs on a rule engine: each procedure has cases (first time, renewal, loss…) and questions, and every document is tied to its conditions and its source.",
    },
    "about_how_verified": {"ar": "كيف نتحقق من المعلومات؟", "en": "How is the information verified?"},
    "about_p3": {
        "ar": "كل إجراء يحمل حالة (مسودة / موثّق) وتاريخ آخر مراجعة ومصادر مصنّفة (رسمي، قنصلي، صحافة، غير رسمي). المعلومات المبنية على مصدر غير رسمي تبقى مسودة حتى يتم التحقق منها.",
        "en": "Every procedure carries a status (draft / verified), a last review date and typed sources (official, consular, press, unofficial). Information based on an unofficial source stays a draft until verified.",
    },

    # --- procedures -------------------------------------------------
    "procedures_title": {"ar": "الإجراءات الإدارية", "en": "Administrative procedures"},
    "all_categories": {"ar": "الكل", "en": "All"},
    "no_items": {"ar": "لا يوجد شيء للعرض بعد.", "en": "Nothing to show yet."},
    "variants_available": {"ar": "الحالات المتاحة", "en": "Available cases"},
    "start_dossier": {"ar": "حضّر ملفي", "en": "Prepare my file"},
    "compare_variants": {"ar": "قارن بين الحالات", "en": "Compare cases"},
    "prerequisites_title": {"ar": "إجراءات يجب إنجازها قبل هذا الإجراء", "en": "Procedures to complete before this one"},
    "prerequisites_hint": {"ar": "هذا الإجراء يتطلب إنجاز الخطوات التالية بالترتيب:", "en": "This procedure requires the following steps, in this order:"},
    "unlocks_title": {"ar": "إجراءات تأتي بعده", "en": "Procedures that come after"},
    "official_link": {"ar": "الموقع الرسمي", "en": "Official website"},
    "sources_title": {"ar": "المصادر", "en": "Sources"},
    "last_verified": {"ar": "آخر مراجعة", "en": "Last verified"},
    "never_verified": {"ar": "لم تتم المراجعة بعد", "en": "not verified yet"},
    "status_draft": {"ar": "مسودة قيد التحقق", "en": "Draft, to be verified"},
    "status_verified": {"ar": "موثّق", "en": "Verified"},
    "stale_warning": {"ar": "هذه المعلومات تحتاج إلى مراجعة، تأكد من المصدر الرسمي.", "en": "This information needs a review, check the official source."},
    "eligibility": {"ar": "الشروط", "en": "Eligibility"},
    "where_to_submit": {"ar": "أين تودع الملف؟", "en": "Where to submit?"},
    "fees": {"ar": "الرسوم", "en": "Fees"},
    "duration": {"ar": "الآجال", "en": "Processing time"},
    "steps": {"ar": "الخطوات", "en": "Steps"},
    "variant_first_time": {"ar": "أول مرة", "en": "First time"},
    "variant_renewal": {"ar": "تجديد", "en": "Renewal"},
    "variant_lost": {"ar": "ضياع أو سرقة", "en": "Lost or stolen"},
    "variant_damaged": {"ar": "تلف", "en": "Damaged"},
    "variant_update": {"ar": "تغيير معلومات", "en": "Change of information"},
    "variant_final": {"ar": "نهائي / دائم", "en": "Final / permanent"},
    "variant_other": {"ar": "حالة أخرى", "en": "Other case"},
    "kind_official": {"ar": "رسمي", "en": "Official"},
    "kind_consular": {"ar": "قنصلي", "en": "Consular"},
    "kind_media": {"ar": "صحافة", "en": "Press"},
    "kind_unofficial": {"ar": "غير رسمي", "en": "Unofficial"},
    "priority_3": {"ar": "أساسية", "en": "Essential"},
    "priority_2": {"ar": "موصى بها", "en": "Recommended"},
    "priority_1": {"ar": "اختيارية", "en": "Optional"},

    # --- wizard -----------------------------------------------------
    "wizard_title": {"ar": "حضّر ملفك", "en": "Prepare your file"},
    "wizard_q_variant": {"ar": "ما هي حالتك؟", "en": "What is your case?"},
    "wizard_q_wilaya": {"ar": "في أي ولاية تودع الملف؟", "en": "In which wilaya will you submit?"},
    "wizard_wilaya_any": {"ar": "— غير محددة —", "en": "— not specified —"},
    "wizard_submit": {"ar": "أنشئ قائمة وثائقي", "en": "Generate my checklist"},
    "wizard_error_variant": {"ar": "اختر حالتك", "en": "Choose your case"},
    "wizard_error_answer": {"ar": "أجب عن السؤال", "en": "Please answer"},

    # --- dossier ----------------------------------------------------
    "my_dossiers": {"ar": "ملفاتي", "en": "My dossiers"},
    "no_dossiers": {"ar": "ليس لديك ملفات بعد.", "en": "You have no dossiers yet."},
    "guest_hint": {"ar": "ملفاتك محفوظة في هذا المتصفح. أنشئ حساباً لتحتفظ بها على أي جهاز.", "en": "Your dossiers are saved in this browser. Create an account to keep them on any device."},
    "progress": {"ar": "نسبة التقدم", "en": "Progress"},
    "essential_left": {"ar": "وثائق أساسية متبقية", "en": "Essential documents left"},
    "mark_ready": {"ar": "علّم كجاهزة", "en": "Mark as ready"},
    "mark_pending": {"ar": "علّم كغير جاهزة", "en": "Mark as not ready"},
    "note_label": {"ar": "ملاحظة", "en": "Note"},
    "expiry_label": {"ar": "تاريخ الانتهاء", "en": "Expiry date"},
    "save": {"ar": "حفظ", "en": "Save"},
    "expired": {"ar": "منتهية الصلاحية", "en": "Expired"},
    "expires_in_days": {"ar": "تنتهي بعد (يوم)", "en": "Expires in (days)"},
    "docs_needed_first": {"ar": "تحتاج أولاً إلى", "en": "You first need"},
    "steps_before": {"ar": "قبل هذا الإجراء:", "en": "Before this procedure:"},
    "offices_title": {"ar": "أين تودع الملف؟", "en": "Where to submit the file"},
    "no_offices": {"ar": "لم تُضَف مكاتب لهذه الولاية بعد. راجع الموقع الرسمي أو الإدارة.", "en": "No offices added for this wilaya yet. Check the official website or the administration."},
    "open_map": {"ar": "افتح الخريطة", "en": "Open map"},
    "download_pdf": {"ar": "تحميل قائمة PDF", "en": "Download PDF checklist"},
    "add_calendar": {"ar": "تذكير بالتقويم (ICS)", "en": "Calendar reminders (ICS)"},
    "delete_dossier": {"ar": "حذف الملف", "en": "Delete dossier"},
    "confirm_delete": {"ar": "هل تريد حذف هذا الملف نهائياً؟", "en": "Delete this dossier permanently?"},
    "dossier_deleted": {"ar": "تم حذف الملف.", "en": "Dossier deleted."},
    "ics_expires": {"ar": "تنتهي صلاحية", "en": "Expires"},
    "ics_none": {"ar": "أضف تاريخ انتهاء لوثيقة واحدة على الأقل أولاً.", "en": "Add an expiry date to at least one document first."},

    # --- PDF --------------------------------------------------------
    "pdf_heading": {"ar": "قائمة الوثائق", "en": "Document checklist"},
    "pdf_col_done": {"ar": "جاهزة", "en": "Done"},
    "pdf_col_doc": {"ar": "الوثيقة", "en": "Document"},
    "pdf_col_priority": {"ar": "الأولوية", "en": "Priority"},
    "pdf_col_qty": {"ar": "العدد", "en": "Qty"},
    "pdf_col_note": {"ar": "ملاحظة", "en": "Note"},
    "pdf_qr": {"ar": "امسح الرمز لفتح أحدث نسخة من هذا الإجراء", "en": "Scan to open the latest version of this procedure"},

    # --- document / compare ------------------------------------------
    "where_to_get": {"ar": "أين تستخرجها؟", "en": "Where to get it"},
    "validity": {"ar": "مدة الصلاحية", "en": "Validity"},
    "months": {"ar": "شهر", "en": "months"},
    "no_validity": {"ar": "غير محددة", "en": "not specified"},
    "required_for": {"ar": "مطلوبة في الإجراءات", "en": "Required for"},
    "requires_first": {"ar": "تحتاج أولاً إلى هذه الوثائق", "en": "You first need these documents"},
    "needed_for_docs": {"ar": "تُطلب لاستخراج", "en": "Needed to obtain"},
    "compare_title": {"ar": "مقارنة الحالات", "en": "Compare cases"},
    "compare_btn": {"ar": "قارن", "en": "Compare"},
    "compare_row_doc": {"ar": "الوثيقة", "en": "Document"},
    "compare_not_required": {"ar": "غير مطلوبة", "en": "not required"},
    "compare_legend": {"ar": "الأسطر الملونة: وثائق تختلف بين الحالتين.", "en": "Highlighted rows: documents that differ between the two cases."},
    "compare_need_two": {"ar": "هذا الإجراء يحتاج حالتين على الأقل للمقارنة.", "en": "This procedure needs at least two cases to compare."},
    "conditional": {"ar": "(حسب حالتك)", "en": "(depends on you)"},

    # --- search -----------------------------------------------------
    "search_results": {"ar": "نتائج البحث", "en": "Search results"},
    "no_results": {"ar": "لا توجد نتائج.", "en": "No results."},
    "results_procedures": {"ar": "إجراءات", "en": "Procedures"},
    "results_documents": {"ar": "وثائق", "en": "Documents"},

    # --- error report -----------------------------------------------
    "report_error": {"ar": "أبلغ عن خطأ", "en": "Report an error"},
    "report_title": {"ar": "أبلغ عن معلومة خاطئة أو قديمة", "en": "Report wrong or outdated information"},
    "report_hint": {"ar": "نراجع كل بلاغ ونحدّث المعلومة إذا لزم.", "en": "We review every report and update the information if needed."},
    "report_message": {"ar": "ما المشكلة؟", "en": "What is wrong?"},
    "report_contact": {"ar": "بريدك (اختياري)", "en": "Your email (optional)"},
    "report_send": {"ar": "إرسال", "en": "Send"},
    "report_cancel": {"ar": "إلغاء", "en": "Cancel"},
    "report_thanks": {"ar": "شكراً، وصلنا بلاغك.", "en": "Thank you, we received your report."},

    # --- accounts ---------------------------------------------------
    "login_title": {"ar": "تسجيل الدخول", "en": "Log in"},
    "login_error": {"ar": "اسم المستخدم أو كلمة المرور غير صحيحة.", "en": "Wrong username or password."},
    "register_title": {"ar": "إنشاء حساب", "en": "Create an account"},
    "register_hint": {"ar": "الحساب اختياري. ملفاتك الحالية تنتقل إلى حسابك تلقائياً.", "en": "An account is optional. Your current dossiers move to your account automatically."},
    "username": {"ar": "اسم المستخدم", "en": "Username"},
    "password": {"ar": "كلمة المرور", "en": "Password"},
    "have_account": {"ar": "عندك حساب؟", "en": "Already have an account?"},
    "no_account": {"ar": "ما عندكش حساب؟", "en": "No account yet?"},

    # --- offline ----------------------------------------------------
    "offline_title": {"ar": "أنت غير متصل", "en": "You are offline"},
    "offline_body": {"ar": "الصفحات التي زرتها سابقاً تبقى متاحة. تحقق من الاتصال وحاول مجدداً.", "en": "Pages you visited before stay available. Check your connection and try again."},

    # --- assistant --------------------------------------------------
    "assistant_title": {"ar": "المساعد الذكي", "en": "Smart assistant"},
    "assistant_intro": {
        "ar": "اسأل عن أي إجراء أو وثيقة. المساعد يجيب فقط من قاعدة بيانات المنصة ولا يخترع معلومات.",
        "en": "Ask about any procedure or document. The assistant answers only from the platform's database and never makes things up.",
    },
    "assistant_mode_llm": {"ar": "الوضع الذكي مفعّل: النموذج اللغوي يصيغ الإجابة من قاعدة البيانات فقط.", "en": "Smart mode is on: the language model writes the answer from the database only."},
    "assistant_mode_db": {"ar": "الوضع البسيط: الإجابة من قاعدة البيانات مباشرة (بدون نموذج لغوي).", "en": "Simple mode: answers come straight from the database (no language model)."},
    "assistant_placeholder": {"ar": "مثلاً: واش نحتاج باش نجدد جواز السفر؟", "en": "e.g. What do I need to renew my passport?"},
    "assistant_send": {"ar": "إرسال", "en": "Send"},
    "assistant_examples": {"ar": "أمثلة: وثائق رخصة السياقة لأول مرة، تجديد بطاقة التعريف", "en": "Examples: documents for a first driving license, renew ID card"},
    "assistant_thinking": {"ar": "جارٍ البحث…", "en": "Searching…"},
    "assistant_error": {"ar": "تعذر الحصول على إجابة، حاول لاحقاً.", "en": "Could not get an answer, try again later."},
    "assistant_empty": {"ar": "اكتب سؤالاً أولاً.", "en": "Type a question first."},
    "assistant_limit": {"ar": "وصلت إلى حد الأسئلة في هذه الساعة، حاول لاحقاً.", "en": "You reached the question limit for this hour, try again later."},
    "assistant_no_info": {"ar": "لا أملك معلومات عن هذا في قاعدة البيانات. تأكد من الموقع الرسمي أو من الإدارة المعنية.", "en": "I have no information about this in the database. Check the official website or the administration."},
    "assistant_fallback_intro": {"ar": "وجدت هذه الصفحات المرتبطة بسؤالك:", "en": "I found these pages related to your question:"},
    "assistant_fallback_note": {"ar": "افتح الصفحة لترى الحالات والوثائق المطلوبة حسب وضعك.", "en": "Open the page to see the cases and the documents required for your situation."},

    # --- staff dashboard --------------------------------------------
    "dash_title": {"ar": "لوحة الإحصائيات والمراجعة", "en": "Statistics & review dashboard"},
    "dash_add_procedure": {"ar": "إجراء جديد", "en": "New procedure"},
    "dash_add_document": {"ar": "وثيقة جديدة", "en": "New document"},
    "dash_procedures": {"ar": "إجراءات", "en": "Procedures"},
    "dash_documents": {"ar": "وثائق", "en": "Documents"},
    "dash_rules": {"ar": "قواعد (وثيقة لكل حالة)", "en": "Rules (document per case)"},
    "dash_dossiers": {"ar": "ملفات أُنشئت", "en": "Dossiers created"},
    "dash_needs_review": {"ar": "إجراءات تحتاج مراجعة", "en": "Procedures needing review"},
    "dash_no_official": {"ar": "قواعد بدون مصدر رسمي", "en": "Rules without an official source"},
    "dash_popular": {"ar": "الإجراءات الأكثر استعمالاً", "en": "Most used procedures"},
    "dash_missing": {"ar": "الوثائق الأكثر نقصاً عند المستخدمين", "en": "Documents users miss the most"},
    "dash_stuck": {"ar": "أين يتوقف المستخدمون؟ (متوسط الاكتمال)", "en": "Where do users get stuck? (average completion)"},
    "dash_searches": {"ar": "عمليات البحث", "en": "Searches"},
    "dash_top_searches": {"ar": "الأكثر بحثاً", "en": "Most searched"},
    "dash_zero_results": {"ar": "بحث بدون نتيجة", "en": "Searches with no result"},
    "dash_zero_hint": {"ar": "أضف هذه الكلمات كمرادفات في حقل الكلمات المفتاحية للإجراء المناسب.", "en": "Add these words as synonyms in the keywords field of the matching procedure."},
    "dash_reports": {"ar": "بلاغات الأخطاء المفتوحة", "en": "Open error reports"},
    "dash_audit": {"ar": "آخر التعديلات", "en": "Recent changes"},
    "dash_nothing": {"ar": "لا شيء حالياً", "en": "Nothing right now"},
    "dash_no_data": {"ar": "لا توجد بيانات بعد", "en": "No data yet"},
}


def tr(key, lang=None):
    """Return the UI string for `key` in `lang` (default: active language)."""
    if lang is None:
        try:
            from django.utils.translation import get_language

            lang = (get_language() or "ar")[:2]
        except Exception:  # pragma: no cover - Django not importable
            lang = "ar"
    entry = STRINGS.get(key)
    if not entry:
        return key
    return entry.get(lang) or entry.get("ar") or entry.get("en") or key
