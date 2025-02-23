from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import Crew, FireRun, CrewTimeReport, Evaluation


class FireRunInline(admin.TabularInline):
    model = FireRun
    fields = (
        "updated_at_link",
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
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-id"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class CrewTimeReportInline(admin.TabularInline):
    model = CrewTimeReport
    fields = (
        "updated_at_link",
        "crew",
        "hotline_in_remarks",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-id"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


class EvaluationInline(admin.TabularInline):
    model = Evaluation
    fields = (
        "updated_at_link",
        "crew",
        "rated_by",
        "date",
        "hotline",
        "document",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    ordering = ["-id"]

    def updated_at_link(self, instance):
        if not hasattr(self, "_admin_url"):
            self._admin_url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', self._admin_url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"


@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("crew_name", "fire__incident_name", "c_number")
    list_display = (
        "updated_at",
        "crew_name",
        "fire",
        "c_number",
        "contract",
        # "modified_by",
    )
    list_editable = (
        "crew_name",
        "fire",
        "c_number",
        "contract",
    )
    ordering = ("fire", "c_number")

    fields = [
        "crew_name",
        "fire",
        "c_number",
        "contract",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("fire",)

    inlines = [
        FireRunInline,
        CrewTimeReportInline,
        EvaluationInline,
    ]

    class Media:
        css = {
            "all": ("core/custom_styles.css",)
        }
