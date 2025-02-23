from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import Fire, Crew


class CrewInline(admin.TabularInline):
    model = Crew
    fields = (
        "updated_at_link",
        "crew_name",
        "fire",
        "c_number",
        "contract",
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


@admin.register(Fire)
class FireAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("incident_name", "agency", "state")
    list_display = (
        "updated_at",
        "fire_number",
        "incident_name",
        "incident_type",
        "reliability_leaving",
        "agency",
        "state",
        # "modified_by",
    )
    list_editable = (
        "fire_number",
        "incident_name",
        "incident_type",
        "reliability_leaving",
        "agency",
        "state",
    )
    ordering = ("-updated_at",)

    fields = [
        "fire_number",
        "incident_name",
        "incident_type",
        "reliability_leaving",
        "agency",
        "state",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("updated_at", "state", "agency")

    inlines = [
        CrewInline,
    ]

    class Media:
        css = {
            "all": ("core/custom_styles.css",)
        }
