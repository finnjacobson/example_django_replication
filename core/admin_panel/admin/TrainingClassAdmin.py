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
        # "employee",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        # "updated_at",
        # "modified_by",
    )
    list_editable = (
        "course",
        "test_score",
        "location",
    )
    ordering = ("-inperson_component", "-online_component")

    fields = [
        # "employee",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        # "employee",
        "updated_at",
        "modified_by",
    )

    list_filter = ("course",)
