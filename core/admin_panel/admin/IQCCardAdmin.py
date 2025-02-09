from django.contrib import admin
from company.models.Employees import IQCCard

@admin.register(IQCCard)
class IQCCardAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", "position", "pack_test", "picture", "date")
    list_display = (
        "id",
        "short_name",
        "position",
        "pack_test",
        "picture",
        "date",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-date",)

    fields = [
        "employee",
        "position",
        "pack_test",
        "picture",
        "date",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "employee",
        "updated_at",
        # "position",
        # "pack_test",
        # "picture",
        # "date",
        # "is_primary",
    )

    list_filter = ("date",)
