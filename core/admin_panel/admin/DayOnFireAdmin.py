from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import DayOnFire, CrewTimeReport


class CrewTimeReportInline(admin.TabularInline):
    model = CrewTimeReport
    fields = (
        "updated_at_link",
        "hotline_in_remarks",
        "modified_by",
        "fire_run",
        # "employee",
        # "link_to_document",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"


@admin.register(DayOnFire)
class DayOnFireAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("fire_run__crew__fire__incident_name", "date")
    list_display = (
        "fire_run",
        "job_title",
        "hours_per_day",
        "updated_at",
        "modified_by",
    )
    ordering = ("-updated_at",)

    fields = [
        "fire_run",
        "job_title",
        "clockin1",
        "clockout1",
        "clockin2",
        "clockout2",
        "hours_per_day",
        "CTR_picture",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
    )

    list_filter = ("fire_run", "job_title",)

    inlines = [
        CrewTimeReportInline,
    ]
