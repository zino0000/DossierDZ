from datetime import date

from django.utils.translation import get_language


def current_lang():
    return (get_language() or "ar")[:2]


def pick(obj, field, lang=None):
    """Return obj.<field>_<lang>, falling back to the other language if empty."""
    lang = lang or current_lang()
    order = [lang] + [l for l in ("ar", "en") if l != lang]
    for code in order:
        value = getattr(obj, f"{field}_{code}", "")
        if value:
            return value
    return ""


def bilingual(field):
    """Property returning the field in the active language (name -> name_ar/name_en)."""
    return property(lambda self: pick(self, field))


def days_since(d):
    if not d:
        return None
    return (date.today() - d).days


def is_stale(d, stale_days):
    age = days_since(d)
    return age is None or age > stale_days
