from django.contrib import admin
from company.models.Employees import DayOnFire

@admin.register(DayOnFire)
class DayOnFireAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("fire_run__crew__fire__incident_name", "date")
    list_display = (
        "id",
        "fire_run",
        "job_title",
        "date",
        "hours_per_day",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "fire_run",
        "job_title",
        "date",
        "clockin1",
        "clockout1",
        "clockin2",
        "clockout2",
        "hours_per_day",
        "CTR_picture",
        "reliability_leaving",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        # "fire_run",
        # "job_title",
        # "date",
        # "clockin1",
        # "clockout1",
        # "clockin2",
        # "clockout2",
        # "hours_per_day",
        # "CTR_picture",
        # "reliability_leaving",
        # "is_primary",
    )

    list_filter = ("fire_run", "job_title", "date",)
