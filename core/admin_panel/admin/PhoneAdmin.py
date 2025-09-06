from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe
from django_admin_flexlist import FlexListAdmin

from core.models import Mqtt_Log
from core.services.MqttScansService import MqttScansService
from dispatch.models.Dispatch import Phone


def beacon_visits_block_for_admin(self, obj, request):
    if not obj.name:
        return ""

    data = list(Mqtt_Log.objects.filter(
        topic="crew/boss",
        beacon__isnull=False,
        phone=obj.name
    ).order_by("timestamp").values_list("timestamp", "beacon"))
    row = [{"timestamp": ts, "beacon_id": beacon} for ts, beacon in data]
    res = MqttScansService.detect_visits(beacon_logs=row)

    html = render_to_string("admin/scans/index.html", {
        "res": res
    }, request=request)

    return mark_safe(html)


@admin.register(Phone)
class PhoneAdmin(FlexListAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("equipment_group")
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # list_display_links = ("updated_at",)

    list_per_page = 100
    search_fields = ("name", "model", "number", "os", "pin", "imei", "serial_number", "make",)
    autocomplete_fields = ("equipment_group",)
    list_display = (
        "__str__",
        "name",
        "model",
        "number",
        "os",
        "pin",
        "imei",
        "serial_number",
        "condition",
        "make",
        "equipment_group",
        "status",
        "needs_maintenance",
        "notes",
        # "updated_at",
    )
    list_editable = (
        "name",
        "model",
        "number",
        "os",
        "pin",
        "imei",
        "serial_number",
        "condition",
        "make",
        "equipment_group",
        "status",
        "needs_maintenance",
        # "notes",
    )
    ordering = ("-updated_at",)

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (None, {
                "fields": (
                    "equipment_group",
                    "name",
                    "model",
                    "number",
                    "os",
                    "pin",
                    "imei",
                    "serial_number",
                    "condition",
                    "make",
                    "status",
                    "needs_maintenance",
                    "notes",
                    "updated_at",
                ),
            }),
        ]

        if obj:
            fieldsets.append((
                None, {
                "fields": (),
                "description": beacon_visits_block_for_admin(self, obj, request)
            }
            ))

        return fieldsets

    readonly_fields = (
        "updated_at",
    )

    list_filter = (
        ("equipment_group", RelatedOnlyFieldListFilter),
        "model",
        "os",
        "condition",
        "make",
        "status",
        "needs_maintenance",
    )

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        for name in ("equipment_group",):
            f = form.base_fields.get(name)
            if not f:
                continue
            w = f.widget
            if isinstance(w, RelatedFieldWidgetWrapper):
                w.can_delete_related = False  # убираем опасный крестик удаления

        return form