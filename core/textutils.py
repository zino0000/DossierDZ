"""Pure text helpers (no Django imports) so they can be unit-tested anywhere."""
import re
import unicodedata
from difflib import SequenceMatcher

_MAP = str.maketrans(
    {
        "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
        "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه", "ـ": "",
        "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
        "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
    }
)


def normalize(text):
    """Lowercase, strip accents/diacritics and unify Arabic letter variants."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.translate(_MAP).lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = text.replace("_", " ")
    return re.sub(r"\s+", " ", text).strip()


def split_keywords(text):
    """Split an admin-typed keyword blob on commas, Arabic commas, semicolons, newlines."""
    if not text:
        return []
    return [p.strip() for p in re.split(r"[,\n;،؛]+", text) if p.strip()]


def score_term(q, term):
    """Similarity (0..1) between a normalized query and a normalized term."""
    if not q or not term:
        return 0.0
    if q == term:
        return 1.0
    if len(q) >= 2 and q in term:
        return 0.9 if term.startswith(q) else 0.8
    per = []
    for qt in q.split():
        best = 0.0
        for tt in term.split():
            if tt == qt:
                best = 1.0
                break
            if len(qt) >= 2 and tt.startswith(qt):
                best = max(best, 0.9)
            elif len(qt) >= 3:
                ratio = SequenceMatcher(None, qt, tt).ratio()
                if ratio >= 0.75:
                    best = max(best, ratio * 0.85)
        per.append(best)
    if per and min(per) > 0:
        return round(0.5 + 0.4 * (sum(per) / len(per)), 3)
    if len(q) >= 3:
        ratio = SequenceMatcher(None, q, term).ratio()
        if ratio >= 0.75:
            return round(ratio * 0.8, 3)
    return 0.0


def best_score(query_norm, terms):
    return max((score_term(query_norm, normalize(t)) for t in terms if t), default=0.0)
