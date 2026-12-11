from django import template

from core.i18n_strings import tr

register = template.Library()


@register.simple_tag
def t(key):
    """UI string in the active language: {% t 'nav_home' %}"""
    return tr(key)


@register.filter
def progress_class(percent):
    try:
        p = int(percent)
    except (TypeError, ValueError):
        return "bg-secondary"
    if p < 40:
        return "bg-danger"
    if p < 80:
        return "bg-warning"
    return "bg-success"


@register.filter
def priority_class(priority):
    return {3: "text-bg-danger", 2: "text-bg-warning", 1: "text-bg-secondary"}.get(priority, "text-bg-secondary")


@register.simple_tag
def priority_label(priority):
    return tr(f"priority_{priority}")


@register.filter
def kind_label(kind):
    return tr(f"kind_{kind}")


@register.filter
def get_item(mapping, key):
    try:
        return mapping.get(key)
    except AttributeError:
        return None


# ---------------------------------------------------------------- icons
from django.utils.safestring import mark_safe  # noqa: E402

from core import icons as _icons  # noqa: E402


@register.simple_tag
def icon(name, css_class=""):
    """Inline SVG icon: {% icon 'check' %} or {% icon 'flag' 'me-1' %}. Unknown names show a folder."""
    return mark_safe(_icons.svg(str(name or ""), css_class))


@register.simple_tag
def brand(size=28):
    """The DossierDZ brand mark (folder + verified check)."""
    return mark_safe(_icons.BRAND_SVG.format(size=int(size)))
