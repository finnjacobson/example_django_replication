from django.contrib import admin
from django.utils.safestring import mark_safe
from company.models.Employees import FireCrew, FireCrewHistory


class FireCrewHistoryInline(admin.TabularInline):
    model = FireCrewHistory
    extra = 0
    can_delete = False
    verbose_name_plural = "History"
    show_change_link = False

    list_display = (
        "employee",
        "modified_by",
        "action",
        "updated_at",
    )
    readonly_fields = (
        "action",
        "employee",
        "modified_by",
        "updated_at",
    )

    ordering = ("-updated_at",)

    def has_add_permission(self, request, obj=None):
        return False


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
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
        "employees_display",
    )

    list_filter = ("name",)
    inlines = [FireCrewHistoryInline]

    def employee_count(self, obj):
        return obj.employees.count()

    employee_count.short_description = "Employees"

    def employee_list(self, obj):
        return ", ".join(obj.employees.values_list("email", flat=True))

    employee_list.short_description = "Employee Emails"

    def employees_display(self, obj):
        employees = obj.employees.all()
        if not employees:
            return "No employees assigned"

        employee_links = [
            f'<a href="/admin/company/employees/{employee.id}/change/" target="_blank" rel="noreferrer noopener">{employee.email}</a>'
            for employee in employees
        ]
        return mark_safe("<br>".join(employee_links))

    employees_display.short_description = "Employees in this crew"

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (None, {
                "fields": ("name", "updated_at", "modified_by")
            }),
        ]
        if obj:
            fieldsets.append(("Employees", {"fields": ("employees_display",)}))
        return fieldsets
