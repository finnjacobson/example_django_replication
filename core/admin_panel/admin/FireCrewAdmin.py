from urllib.parse import urlencode

from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe
from company.models.Employees import FireCrew, FireCrewHistory


class FireCrewHistoryInline(admin.TabularInline):
    model = FireCrewHistory
    extra = 0
    can_delete = False
    verbose_name_plural = "History"
    show_change_link = False

    list_display = (
        "updated_at",
        "employee",
        "modified_by",
        "action",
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

    @admin.display(description="Cards")
    def card_link(self, instance):
        if instance.pk:
            url = reverse("cards_crew_create") + "?" + urlencode({"crew": instance.pk})
            return format_html('<a href="{}" target="_blank" rel="noreferrer noopener">{}</a>', url, "cards")
        return "-"

    list_per_page = 100
    search_fields = ("employees__email", "name")
    list_display = (
        "updated_at",
        "name",
        "crew_boss",
        "employee_list",
        "employee_count",
        "card_link",
        "group",
        "visible",
        # "modified_by",
    )
    list_editable = (
        "group",
        "visible",
        "name",
    )
    ordering = ("-updated_at",)

    readonly_fields = (
        "crew_boss",
        "updated_at",
        "modified_by",
        "employees_display",
    )

    list_filter = ("name", "group", "visible",)
    inlines = (FireCrewHistoryInline,)

    @admin.display(description="Employees")
    def employee_count(self, obj):
        return obj.employees.count()

    @admin.display(description="Employee Emails")
    def employee_list(self, obj):
        # return ", ".join(obj.employees.values_list("email", flat=True))

        return format_html(
            "<ul style='margin: 0; padding-left: 1.2em; list-style-type: none;'>{}</ul>",
            format_html_join("", "<li>{}</li>", ((str(i),) for i in obj.employees.values_list("email", flat=True)))
        )

    @admin.display(description="Employees in this crew")
    def employees_display(self, obj):
        employees = obj.employees.all()
        if not employees:
            return "No employees assigned"

        employee_links = [
            f'<a href="/admin/company/employees/{employee.id}/change/" target="_blank" rel="noreferrer noopener">{employee.email}</a>'
            for employee in employees
        ]
        return mark_safe("<br>".join(employee_links))

    def get_fieldsets(self, request, obj=None):
        fieldsets = [
            (None, {
                "fields": ("name", "crew_boss", "group", "visible", "updated_at", "modified_by")
            }),
        ]
        if obj:
            fieldsets.append(("Employees", {"fields": ("employees_display",)}))
        return fieldsets
