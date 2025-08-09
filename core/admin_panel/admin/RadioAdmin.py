from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter

from dispatch.models.Dispatch import Radio


@admin.register(Radio)
class RadioAdmin(admin.ModelAdmin):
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