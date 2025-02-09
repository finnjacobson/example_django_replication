from django.contrib import admin
from company.models.Employees import FireRun

@admin.register(FireRun)
class FireRunAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    def short_name(self, obj):
        if len(obj.employee.email) > 36:
            return f"{obj.employee.email[:36]}..."
        return obj.employee.email

    short_name.short_description = "Email"

    list_per_page = 100
    search_fields = ("crew__fire__incident_name", "job_title")
    list_display = (
        "id",
        "short_name",
        "crew",
        "rate_of_pay",
        "job_title",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("crew",)

    fields = [
        "employee",
        "crew",
        "rate_of_pay",
        "job_title",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "crew",
        # "rate_of_pay",
        # "job_title",
        # "CRWB_potential",
        # "rating",
        # "ranking",
        # "professionalism_rating",
        # "attitude_rating",
        # "sawyer_rating",
        # "is_primary",
    )

    list_filter = ("crew", "job_title")
