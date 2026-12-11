
# DossierDZ

منصة تساعد المواطن على معرفة الوثائق المطلوبة لأي إجراء إداري حسب حالته، وتوجّهه إلى المصدر الرسمي.
A platform that tells citizens which documents they need for an administrative procedure, based on their own situation, and links to the official source.

# Contributors
* Kelanemer Marouane Khalil
* Dahamani Mohamed Amine
# how to run

```bash
python -m venv venv
venv\Scripts\activate          
pip install -r requirements.txt
python setup_project.py        
python manage.py runserver
```

* Site: http://127.0.0.1:8000/
* Admin (add procedures, documents, rules): http://127.0.0.1:8000/admin/
* Dashboard (statistics, what needs review): http://127.0.0.1:8000/dashboard/ (staff only)
* API: http://127.0.0.1:8000/api/procedures/
* Tests: `python manage.py test`



## What is inside


| Rule engine: case + answers → documents | 
| Per-procedure questions with conditions | 
| Fuzzy search (Arabic/Darija/French, typos, synonyms) | 
| Progress with weights (essential 3, recommended 2, optional 1) | 
| Prerequisite procedures + document dependencies | 
| Compare two cases side by side | 
| Notes + expiry date per document, ICS calendar reminders | 
| PDF checklist with QR code (Arabic shaping) | 
| Offices by wilaya | 
| "Report an error" button → dashboard | 


## Managing the content (no code needed)

1. **Admin → Procedures → Add**: name (AR/EN), search synonyms (`keywords`), official link, sources.
2. Add its **Questions** (with Choices): e.g. `age` → adult / minor.
3. Open each **Variant** (case) and add its **Requirements**: document, priority, quantity, note and — if needed — the *conditions* (show only if the user chose these answers).
4. Check it against the official source, then use the action **Mark as verified today**.

Rule semantics: answers of different questions are combined with AND, choices of the same question with OR; no conditions = always required.

## About the starter data (important)

`seed_demo` creates 58 wilayas and three example procedures (biometric passport, biometric ID card, driving license).
**Everything is created as DRAFT**: the documents come from the sources listed on each procedure (a consulate page, an embassy page
and an unofficial blog) plus general knowledge, and the official portal pages could not be opened from the build environment.
Compare every rule with the official source before marking it verified. The dashboard lists the rules that still have no official source.
Algeria's administrative division has changed in recent years: check the wilaya list in the admin.

## AI assistant

Works out of the box in "simple mode" (answers straight from the database). For smart mode:

```bash
set ANTHROPIC_API_KEY=your-key        # Linux/macOS: export ANTHROPIC_API_KEY=your-key
```

The model only receives the matching database records as context, is told not to invent anything, and replies with links to the sources.
No match → it says it has no information (the model is not called).





