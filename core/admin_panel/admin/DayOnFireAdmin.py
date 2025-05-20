from django.contrib import admin

from company.models.Employees import DayOnFire


@admin.register(DayOnFire)
class DayOnFireAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ()
    list_display = (
        "updated_at",
        "fire_run",
        "crew_time_report",
        "job_title",
        "hours_per_day",
        "document_preview",
        "scans",
        # "modified_by",
    )
    list_editable = (
        "fire_run",
        "crew_time_report",
        "job_title",
        "hours_per_day",
    )
    ordering = ("-updated_at",)

    fields = (
        "fire_run",
        "crew_time_report",
        "job_title",
        "clockin1",
        "clockout1",
        "clockin2",
        "clockout2",
        "hours_per_day",
        "document",
        "document_preview",
        "scans",
        "updated_at",
        "modified_by",
    )
    readonly_fields = (
        "document_preview",
        "updated_at",
        "modified_by",
    )

    list_filter = ("fire_run", "job_title",)
