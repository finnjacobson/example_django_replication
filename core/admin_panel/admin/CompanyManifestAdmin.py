from django.contrib import admin
from exchange.models.Contacts import CompanyManifest

@admin.register(CompanyManifest)
class CompanyManifestAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

    list_per_page = 100
    search_fields = ("contact__email", "year",)
    list_display = (
        "id",
        "contact",
        "year",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-year",)

    fields = [
        "contact",
        "year",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "contact",
        # "year",
        # "is_primary",
    )

    list_filter = ("year",)
