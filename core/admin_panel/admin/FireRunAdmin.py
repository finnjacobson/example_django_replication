from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import FireRun, DayOnFire


class DayOnFireInline(admin.TabularInline):
    model = DayOnFire
    fields = (
        "updated_at_link",
        "fire_run",
        "crew_time_report",
        "job_title",
        "clockin1",
        "clockout1",
        "clockin2",
        "clockout2",
        "hours_per_day",
        "CTR_picture",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


@admin.register(FireRun)
class FireRunAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "crew__fire__incident_name",)
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
        # "modified_by",
    )
    list_editable = (
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
    )
    ordering = ("crew",)

    fields = [
        "updated_at",
        "employee",
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("crew",)

    inlines = [
        DayOnFireInline,
    ]

    class Media:
        css = {
            "all": ("core/custom_styles.css",)
        }
