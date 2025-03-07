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
    autocomplete_fields = ["employee"]
    list_display = (
        "employee",
        "test_score",
        "training_class",
        "document",
        "document_preview",
        # "updated_at",
        # "modified_by",
    )
    list_editable = (
        "test_score",
        # "training_class",
        "document",
    )
    ordering = ("-updated_at",)

    fields = [
        "employee",
        "test_score",
        "training_class",
        "document",
        "document_preview",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
        "document_preview",
    )

    list_filter = ("training_class",)
