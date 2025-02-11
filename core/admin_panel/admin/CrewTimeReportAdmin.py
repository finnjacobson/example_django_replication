from django.contrib import admin
from company.models.Employees import CrewTimeReport

@admin.register(CrewTimeReport)
class CrewTimeReportAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ()
    list_display = (
        "fire_run",
        "hotline_in_remarks",
        "link_to_document",
        "updated_at",
        "modified_by",
    )
    ordering = ("fire_run",)

    fields = [
        "fire_run",
        "hotline_in_remarks",
        "link_to_document",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
    )

    list_filter = ("fire_run",)
