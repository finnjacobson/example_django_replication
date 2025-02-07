from django.contrib import admin
from company.models.Employees import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "training_class__course__training_class_type")
    list_display = (
        "id",
        "employee",
        "training_class",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-training_class",)

    fields = [
        "employee",
        "training_class",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        # "training_class",
        # "is_primary",
        "updated_at",
        "modified_by",
    )

    list_filter = ("training_class",)
