from django.contrib import admin
from company.models.Employees import MSPA


@admin.register(MSPA)
class MSPAAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "MSPA_number",)

    def short_name(self, obj):
        if len(obj.employee.email) > 36:
            return f"{obj.employee.email[:36]}..."
        return obj.employee.email

    short_name.short_description = "Email"

    list_display = (
        # "id",
        "short_name",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "link_to_document",
    )
    ordering = ("-expiration_date",)

    list_editable = ()

    fields = [
        "employee",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "link_to_document",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "issue_date",
        # "expiration_date",
        # "MSPA_number",
        # "link_to_document",
    )

    list_filter = ()
