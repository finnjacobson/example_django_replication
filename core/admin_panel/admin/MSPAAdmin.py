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

    list_display = (
        "employee",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "link_to_document",
    )
    list_editable = (
        # "dispatch_status",
    )
    ordering = ("-expiration_date",)

    fields = [
        "employee",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "link_to_document",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ()
