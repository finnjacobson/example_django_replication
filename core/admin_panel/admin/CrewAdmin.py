from django.contrib import admin
from company.models.Employees import Crew


@admin.register(Crew)
class CrewAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("crew_boss__email", "fire__incident_name", "c_number")
    list_display = (
        "crew_boss",
        "fire",
        "c_number",
        "contract",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("fire", "c_number")

    fields = [
        "crew_boss",
        "fire",
        "c_number",
        "contract",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "crew_boss",
        "updated_at",
        # "fire",
        # "c_number",
        # "contract",
        # "is_primary",
    )

    list_filter = ("fire",)
