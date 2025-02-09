from django.contrib import admin
from company.models.Employees import Fire

@admin.register(Fire)
class FireAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("incident_name", "agency", "state")
    list_display = (
        "id",
        "fire_number",
        "incident_name",
        "incident_type",
        "agency",
        "state",
        "month_year",
        "hotline_shifts",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-fire_number",)

    fields = [
        "fire_number",
        "incident_name",
        "incident_type",
        "agency",
        "state",
        "month_year",
        "hotline_shifts",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        # "fire_number",
        # "incident_name",
        # "incident_type",
        # "agency",
        # "state",
        # "month_year",
        # "hotline_shifts",
        # "is_primary",
    )

    list_filter = ("agency", "state")
