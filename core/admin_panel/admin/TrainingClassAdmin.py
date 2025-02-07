from django.contrib import admin
from exchange.models.Contacts import TrainingClass

@admin.register(TrainingClass)
class TrainingClassAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("contact__email", "instructor__email", "course__training_class_type", "location")
    list_display = (
        "id",
        "contact",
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
        "contact",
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
        # "contact",
        # "instructor",
        # "course",
        # "test_score",
        # "inperson_component",
        # "online_component",
        # "location",
        # "is_primary",
    )

    list_filter = ("course", "instructor")
