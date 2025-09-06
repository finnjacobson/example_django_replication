from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django_admin_flexlist import FlexListAdmin

from dispatch.models.Dispatch import Radio


@admin.register(Radio)
class RadioAdmin(FlexListAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("equipment_group")
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # list_display_links = ("updated_at",)

    list_per_page = 100
    search_fields = ("model", "serial_number", "make",)
    autocomplete_fields = ("equipment_group",)
    list_display = (
        "__str__",
        "model",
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
        "model",
        "serial_number",
        "condition",
        "make",
        "equipment_group",
        "status",
        "needs_maintenance",
        # "notes",
    )
    ordering = ("-updated_at",)

    fields = (
        "equipment_group",
        "model",
        "serial_number",
        "condition",
        "make",
        "status",
        "needs_maintenance",
        "notes",
        "updated_at",
    )
    readonly_fields = (
        "updated_at",
    )

    list_filter = (
        ("equipment_group", RelatedOnlyFieldListFilter),
        "model",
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
