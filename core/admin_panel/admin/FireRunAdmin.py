from dalf.admin import DALFModelAdmin, DALFRelatedFieldAjax
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import FireRun, DayOnFire


class DayOnFireInline(admin.TabularInline):
    model = DayOnFire
    fields = (
        "updated_at_link",
        "date",
        "fire_run",
        "crew_time_report",
        "job_title",
        # "clockin1",
        # "clockout1",
        # "clockin2",
        # "clockout2",
        "hotline_in_remarks",
        "operational_periods",
        "hours_per_day",
        "document_preview",
    )
    readonly_fields = (
        "document_preview",
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ("-id",)

    @admin.display(description="Updated At")
    def updated_at_link(self, instance):
        url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))


@admin.register(FireRun)
class FireRunAdmin(DALFModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100

    search_fields = ("employee__email", "crew__fire__fire_number", "crew__c_number", "crew__fire__incident_name",)
    list_filter = (
        ("crew", DALFRelatedFieldAjax),
    )

    autocomplete_fields = ("employee", "crew")
    list_display = (
        "updated_at",
        "employee",
        "job_title",
        # "firefighter_name",
        "start_date",
        "total_shift_tickets",
        "operational_periods",
        "activity_code",
        "fuel_type",
        "fire_size",
        "eval_hotline",
        "hotline_in_remarks",
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
        "created_at",
        # "modified_by",
    )
    list_editable = (
        # "crew",
        "job_title",
        # "firefighter_name",
        "start_date",
        "total_shift_tickets",
        "operational_periods",
        "activity_code",
        "fuel_type",
        "fire_size",
        "eval_hotline",
        "hotline_in_remarks",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
    )
    ordering = ()

    fields = (
        "employee",
        "job_title",
        # "firefighter_name",
        "start_date",
        "total_shift_tickets",
        "operational_periods",
        "activity_code",
        "fuel_type",
        "fire_size",
        "eval_hotline",
        "hotline_in_remarks",
        "crew",
        "CRWB_potential",
        "rating",
        "ranking",
        "professionalism_rating",
        "attitude_rating",
        "sawyer_rating",
        "month_year",
        "hotline_shifts",
        ("updated_at",
         "modified_by"),
    )
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    inlines = (
        DayOnFireInline,
    )

    class Media:
        css = {
            "all": (
                "core/DALFRelatedFieldAjax.css",
                # "grappelli/css/admin_breadcrumbs.css",
            )
        }
        js = (
            # "grappelli/js/admin_breadcrumbs.js",
        )
