from django.contrib import admin
from company.models.Employees import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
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
    search_fields = ("employee__email", "training_class__course__training_class_type")
    list_display = (
        "short_name",
        "test_score",
        "training_class",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-training_class",)

    fields = [
        "employee",
        "test_score",
        "training_class",
        "link_to_document",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        "updated_at",
        # "training_class",
        # "is_primary",
        # "modified_by",
    )

    list_filter = ("training_class",)
