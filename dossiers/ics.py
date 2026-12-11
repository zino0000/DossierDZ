"""Tiny iCalendar writer (no dependency). One all-day event per expiring document."""
from datetime import date, datetime, timezone


def _esc(text):
    return (
        str(text or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r", "")
        .replace("\n", "\\n")
    )


def _fold(line):
    """Fold to 75 octets per RFC 5545 without cutting a UTF-8 character."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, current = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        limit = 75 if not parts else 74
        if len(current) + len(b) > limit:
            parts.append(current)
            current = b
        else:
            current += b
    parts.append(current)
    return "\r\n ".join(p.decode("utf-8") for p in parts)


def build_ics(events, now=None, alarm_days=14):
    """events: list of dicts {uid, summary, description, date(datetime.date)}."""
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//DossierDZ//EN", "CALSCALE:GREGORIAN"]
    for ev in events:
        d = ev["date"]
        lines += [
            "BEGIN:VEVENT",
            f"UID:{ev['uid']}@dossierdz",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
            f"SUMMARY:{_esc(ev['summary'])}",
            f"DESCRIPTION:{_esc(ev.get('description', ''))}",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{_esc(ev['summary'])}",
            f"TRIGGER:-P{int(alarm_days)}D",
            "END:VALARM",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(l) for l in lines) + "\r\n"
