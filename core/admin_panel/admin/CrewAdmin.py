from django.contrib import admin
from company.models.Employees import Crew

@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", "fire__incident_name", "c_number")
    list_display = (
        "id",
        "short_name",
        "fire",
        "c_number",
        "contract",
        "crew_boss",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("fire", "c_number")

    fields = [
        "employee",
        "fire",
        "c_number",
        "contract",
        "crew_boss",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "fire",
        # "c_number",
        # "contract",
        # "crew_boss",
        # "is_primary",
    )

    list_filter = ("fire",)
