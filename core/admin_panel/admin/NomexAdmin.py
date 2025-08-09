from django.contrib import admin

from dispatch.models.Dispatch import Nomex


@admin.register(Nomex)
class NomexAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("equipment_group")
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # list_display_links = ("updated_at",)

    list_per_page = 100
    search_fields = ()
    autocomplete_fields = ("equipment_group",)
    list_display = (
        "updated_at",
        "__str__",
        "type",
        "size",
        "serial_number",
        "condition",
        "equipment_group",
        "status",
        "needs_maintenance",
        "notes",
    )
    list_editable = (
        "equipment_group",
        "type",
        "size",
        "serial_number",
        "condition",
        "status",
        "needs_maintenance",
        # "notes",
    )
    ordering = ("-updated_at",)

    fields = (
        "equipment_group",
        "type",
        "size",
        "serial_number",
        "condition",
        "status",
        "needs_maintenance",
        "notes",
        "updated_at",
    )
    readonly_fields = (
        "updated_at",
    )

    list_filter = ("equipment_group", "needs_maintenance", "status",)
