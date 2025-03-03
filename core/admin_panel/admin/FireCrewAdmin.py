from django.contrib import admin

from company.models.Employees import FireCrew

@admin.register(FireCrew)
class FireCrewAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employees__email", "name")
    list_display = (
        "updated_at",
        "name",
        "employee_list",
        "employee_count",
        # "modified_by",
    )
    list_editable = (
        "name",
    )
    ordering = ("-updated_at",)

    fields = [
        "name",
        "employees",
        "updated_at",
        "modified_by",
    ]
    filter_horizontal = ("employees",)
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("name",)

    def employee_count(self, obj):
        return obj.employees.count()

    employee_count.short_description = "Employees"

    def employee_list(self, obj):
        return ", ".join(obj.employees.values_list("email", flat=True))

    employee_list.short_description = "Employee Emails"
