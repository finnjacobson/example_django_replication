from django.contrib import admin
from company.models.Employees import CompanyManifest


@admin.register(CompanyManifest)
class ManifestAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "year",)
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "year",
        "date_temporary",

    )
    list_editable = (
        "year",
        "date_temporary",
    )
    ordering = ("-updated_at",)

    fields = [
        "employee",
        "year",
        "date_temporary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("year",)
