from django.contrib import admin
from company.models.Employees import CrewTimeReport

@admin.register(CrewTimeReport)
class CrewTimeReportAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "link_to_document")
    list_display = (
        "id",
        "fire_run",
        "employee",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("fire_run",)

    fields = [
        "fire_run",
        "employee",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "fire_run",
        # "employee",
        # "link_to_document",
        # "is_primary",
    )

    list_filter = ("fire_run",)
