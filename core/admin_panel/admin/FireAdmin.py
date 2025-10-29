from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from django_admin_flexlist import FlexListAdmin

from company.models.Employees import Fire, Crew


class CrewInline(admin.TabularInline):
    model = Crew
    autocomplete_fields = ("fire",)
    fields = (
        # "updated_at_link",
        "crew_name",
        # "crew_boss",
        "fire",
        "c_number",
        "contract",
    )
    readonly_fields = (
        "updated_at_link",
    )
    extra = 0
    can_delete = True
    show_change_link = True
    ordering = ("-id",)

    @admin.display(description="Updated At")
    def updated_at_link(self, instance):
        url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))


@admin.register(Fire)
class FireAdmin(FlexListAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 250
    search_fields = ("fire_number", "incident_name", "agency", "state")
    list_display = (
        # "updated_at",
        "fire_number",
        "incident_name",
        "incident_type",
        # "reliability_leaving",
        "agency",
        "state",
        "activity_code",
        "fuel_type",
        "fire_size",
        # "modified_by",
    )
    list_editable = (
        # "fire_number",
        "incident_name",
        "incident_type",
        # "reliability_leaving",
        "agency",
        "state",
        "activity_code",
        "fuel_type",
        "fire_size",
    )
    ordering = ()

    fields = (
        "fire_number",
        "incident_name",
        "incident_type",
        # "reliability_leaving",
        "agency",
        "state",
        "activity_code",
        "fuel_type",
        "fire_size",
        ("updated_at",
         "modified_by"),
    )
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("updated_at", "state", "agency")

    inlines = (
        CrewInline,
    )
