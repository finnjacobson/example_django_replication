from django.contrib import admin
from company.models.Employees import CompanyManifest

@admin.register(CompanyManifest)
class CompanyManifestAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("employee__email", "year",)
    list_display = (
        "id",
        "employee",
        "year",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-year",)

    fields = [
        "employee",
        "year",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "year",
        # "is_primary",
    )

    list_filter = ("year",)
