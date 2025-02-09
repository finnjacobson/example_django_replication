from django.contrib import admin
from company.models.Employees import IdentificationDocuments

@admin.register(IdentificationDocuments)
class IdentificationDocumentsAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", )
    list_display = (
        "id",
        "short_name",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        "link_to_document",
        "endorsement",
        "restriction",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-expiration_date",)

    list_editable = ()

    fields = [
        "employee",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        "link_to_document",
        "endorsement",
        "restriction",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "type",
        # "issue_date",
        # "expiration_date",
        # "number",
        # "link_to_document",
        # "endorsement",
        # "restriction",
        # "is_primary",
    )

    list_filter = ("type", )
