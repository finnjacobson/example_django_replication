from django.contrib import admin
from company.models.Employees import RateOfPay

@admin.register(RateOfPay)
class RateOfPayAdmin(admin.ModelAdmin):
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
    search_fields = ("base_rate", "bonus_rate", "office_rate")
    list_display = (
        "short_name",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
        "val_temporary",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-base_rate", "-bonus_rate", "-office_rate")

    fields = [
        "employee",
        "base_rate",
        "bonus_rate",
        "office_rate",
        "year_temporary",
        "val_temporary",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "base_rate",
        # "bonus_rate",
        # "office_rate",
        # "is_primary",
    )

    list_filter = ()
