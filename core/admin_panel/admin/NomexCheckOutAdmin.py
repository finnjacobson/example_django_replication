from django.contrib import admin
from company.models.Employees import NomexCheckOut

@admin.register(NomexCheckOut)
class NomexCheckOutAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    def short_name(self, obj):
        if len(obj.employee.email) > 36:
            return f"{obj.employee.email[:36]}..."
        return obj.employee.email

    short_name.short_description = "Email"

    list_per_page = 100
    search_fields = ("employee__email", "date", "pants_serial_number", "shirt_serial_number")
    list_display = (
        "id",
        "short_name",
        "date",
        "pants_serial_number",
        "shirt_serial_number",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "employee",
        "date",
        "pants_serial_number",
        "shirt_serial_number",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "date",
        # "pants_serial_number",
        # "shirt_serial_number",
        # "is_primary",
    )

    list_filter = ("date",)
