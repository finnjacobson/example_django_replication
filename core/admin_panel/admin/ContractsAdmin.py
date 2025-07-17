from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter

from dispatch.models import Contracts


@admin.register(Contracts)
class ContractsAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ()
    autocomplete_fields = ("dispatch", "firecrew",)

    list_display_links = ("created_at", "updated_at",)

    list_display = (
        # "__str__",
        "dispatch",
        "firecrew",
        "number",
        "type_category",
        "type_number",
        "dispatch_address",
        "region",
        "agency",
        "rate",
        "expiration_date",
        "award_sheet_file",
        "updated_at",
        "created_at",
    )
    list_editable = (
        "dispatch",
        "firecrew",
        "number",
        "type_category",
        "type_number",
        "dispatch_address",
        "region",
        "agency",
        "rate",
        "expiration_date",
        # "award_sheet_file",
    )
    ordering = ("-updated_at",)

    fields = (
        "dispatch",
        "firecrew",
        "number",
        "type_category",
        "type_number",
        "dispatch_address",
        "region",
        "agency",
        "rate",
        "expiration_date",
        "award_sheet_file",
        ("created_at", "updated_at"),
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_filter = (
        ("dispatch", RelatedOnlyFieldListFilter),
        ("firecrew", RelatedOnlyFieldListFilter),
        "type_category",
        "region",
        "agency",
    )
