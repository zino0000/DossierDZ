"""Audit log: records who created / changed / deleted catalog rules."""
from django.apps import apps
from django.db.models.signals import m2m_changed, post_delete, post_save, pre_save

from .middleware import get_current_user

AUDIT_ENABLED = True  # the seed command switches this off

AUDITED = [
    ("catalog", "Source"),
    ("catalog", "Procedure"),
    ("catalog", "Variant"),
    ("catalog", "Question"),
    ("catalog", "Choice"),
    ("catalog", "Document"),
    ("catalog", "Requirement"),
    ("locations", "Office"),
]


def _snapshot(instance):
    return {f.name: str(getattr(instance, f.attname, "")) for f in instance._meta.concrete_fields}


def _write(action, instance, changes=None):
    if not AUDIT_ENABLED:
        return
    from .models import AuditLog

    AuditLog.objects.create(
        user=get_current_user(),
        action=action,
        model_name=instance.__class__.__name__,
        object_id=str(instance.pk),
        object_repr=str(instance)[:250],
        changes=changes or {},
    )


def _pre_save(sender, instance, raw=False, **kwargs):
    if raw or not instance.pk:
        return
    try:
        old = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
    instance._audit_old = _snapshot(old)


def _post_save(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    if created:
        _write("create", instance)
        return
    old = getattr(instance, "_audit_old", {})
    new = _snapshot(instance)
    diff = {k: {"from": old.get(k), "to": v} for k, v in new.items() if old.get(k) != v}
    if diff:
        _write("update", instance, diff)


def _post_delete(sender, instance, **kwargs):
    _write("delete", instance)


def _conditions_changed(sender, instance, action, **kwargs):
    if action in ("post_add", "post_remove", "post_clear"):
        _write("update", instance, {"conditions": {"action": action}})


for app_label, model_name in AUDITED:
    model = apps.get_model(app_label, model_name)
    pre_save.connect(_pre_save, sender=model, weak=False, dispatch_uid=f"audit_pre_{model_name}")
    post_save.connect(_post_save, sender=model, weak=False, dispatch_uid=f"audit_post_{model_name}")
    post_delete.connect(_post_delete, sender=model, weak=False, dispatch_uid=f"audit_del_{model_name}")

_req = apps.get_model("catalog", "Requirement")
m2m_changed.connect(
    _conditions_changed, sender=_req.conditions.through, weak=False, dispatch_uid="audit_req_conditions"
)
