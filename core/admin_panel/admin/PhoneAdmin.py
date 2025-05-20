from django.contrib import admin

from dispatch.models.Dispatch import Phone


@admin.register(Phone)
class PhoneAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # list_display_links = ("updated_at",)

    list_per_page = 100
    search_fields = ()
    # autocomplete_fields = ("equipment_group",)
    list_display = (
        "__str__",
        "make",
        "name",
        "model",
        "number",
        "os",
        "pin",
        "imei",
        "serial_number",
        "condition",
        # "equipment_group",
        # "updated_at",
    )
    list_editable = (
        "make",
        "name",
        "model",
        "number",
        "os",
        "pin",
        "imei",
        "serial_number",
        "condition",
        # "equipment_group",
    )
    ordering = ("-updated_at",)

    fields = (
        "make",
        "name",
        "model",
        "number",
        "os",
        "pin",
        "imei",
        "serial_number",
        "condition",
        # "equipment_group",
        "updated_at",
    )
    readonly_fields = (
        "updated_at",
    )

    # list_filter = ("equipment_group",)
