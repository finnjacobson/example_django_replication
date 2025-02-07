from django.contrib import admin
from company.models.Employees import TrainingClass

@admin.register(TrainingClass)
class TrainingClassAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("employee__email", "instructor__email", "course__training_class_type", "location")
    list_display = (
        "id",
        "employee",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        # "is_primary",
        "updated_at",
        "modified_by",
    )
    ordering = ("-inperson_component", "-online_component")

    fields = [
        "employee",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        # "is_primary",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        # "instructor",
        # "course",
        # "test_score",
        # "inperson_component",
        # "online_component",
        # "location",
        # "is_primary",
    )

    list_filter = ("course", "instructor")
