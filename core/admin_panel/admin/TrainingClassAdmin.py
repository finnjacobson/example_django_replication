from django.contrib import admin

from company.models.Employees import TrainingClass, Student


class StudentInline(admin.TabularInline):
    show_change_link = False
    model = Student
    autocomplete_fields = ("employee",)
    fields = (
        # "updated_at_link",
        "employee",
        "test_score",
        "training_class",
        "document_preview",
        "document",
        # "updated_at",
        # "modified_by",
    )
    readonly_fields = (
        # "updated_at_link",
        # "employee",
        # "test_score",
        # "training_class",
        # "document",
        "document_preview",
        # "updated_at",
        # "modified_by",
    )
    extra = 0
    can_delete = True
    ordering = ("-updated_at",)

    # def updated_at_link(self, instance):
    #     url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
    #     return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))
    #
    # updated_at_link.short_description = "Updated At"


@admin.register(TrainingClass)
class TrainingClassAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False
    autocomplete_fields = ("course", "instructor")
    list_per_page = 50
    search_fields = ("instructor__email", "date", "course__training_type__name", "location")
    list_display = (
        # "employee",
        "date",
        "course",
        "instructor",
        "test_score",
        "location",
        "document",
        # "document_preview",
        "students_count",
    )
    list_editable = (
        "course",
        "test_score",
        "location",
        # "document",
    )
    ordering = ("-date",)

    fields = (
        # "employee",
        "instructor",
        "course",
        "test_score",
        "date",
        "location",
        "document",
        "document_preview",
        "updated_at",
        "modified_by",
        "students_count",
    )
    readonly_fields = (
        # "employee",
        "updated_at",
        "modified_by",
        "document_preview",
        "students_count",
    )

    list_filter = ("course",)

    inlines = (
        StudentInline,
    )

    @admin.display(description="Students Count")
    def students_count(self, obj):
        return obj.student_entries.count()
