from django.contrib import admin
from company.models.Employees import IdentificationDocuments


@admin.register(IdentificationDocuments)
class IdentificationDocumentsAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email",)
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        "endorsement",
        "restriction",
        "document",
        "document_preview",
        # "updated_at",
        # "modified_by",
    )
    list_editable = (
        "document",
    )
    ordering = ("-updated_at",)

    fields = [
        "employee",
        "type",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "number",
        "endorsement",
        "restriction",
        "document",
        "document_preview",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        "updated_at",
        "modified_by",
        "document_preview",
    )

    list_filter = ("type",)
