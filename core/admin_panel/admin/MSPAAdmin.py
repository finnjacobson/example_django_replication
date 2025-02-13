from django.contrib import admin

from company.models.Employees import MSPA


@admin.register(MSPA)
class MSPAAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    # def file_link(self, obj):
    #     if obj.link_to_document:
    #         url = obj.link_to_document.url
    #         file_name = os.path.basename(obj.link_to_document.name)
    #         return format_html('<a href="{}">{}</a>', url, file_name)
    #     return '-'
    # file_link.short_description = 'document'

    list_per_page = 100
    search_fields = ("employee__email", "MSPA_number",)
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        # "file_link",
        "document",
    )
    list_editable = (
        "document",
        # "dispatch_status",
    )
    ordering = ("-expiration_date",)

    fields = [
        "employee",
        "issue_date",
        "expiration_date",
        "expiration_date_temporary",
        "MSPA_number",
        "document",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ()
