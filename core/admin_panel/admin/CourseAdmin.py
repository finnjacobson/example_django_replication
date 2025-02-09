from django.contrib import admin
from company.models.Employees import Course

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("training_class_type", "governing_body")
    list_display = (
        "id",
        "training_class_type",
        "inperson_required",
        "governing_body",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    fields = [
        "training_class_type",
        "inperson_required",
        "governing_body",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        # "training_class_type",
        # "inperson_required",
        # "governing_body",
        # "is_primary",
    )

    list_filter = ("training_class_type", "inperson_required")
