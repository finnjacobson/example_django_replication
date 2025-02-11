from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import Crew, FireRun


class FireRunInline(admin.TabularInline):
    model = FireRun
    fields = (
        "updated_at_link",
        "modified_by",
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
        "modified_by",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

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
        "crew_name",
        "fire",
        "c_number",
        "contract",
        "updated_at",
        "modified_by",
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
    )

    list_filter = ("fire",)

    inlines = [
        FireRunInline,
    ]
