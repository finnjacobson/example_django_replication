from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import TrainingClass, Student


class StudentInline(admin.TabularInline):
    model = Student
    fields = (
        "updated_at_link",
        "employee",
        "test_score",
        "training_class",
        "document",
        "document_preview",
        # "updated_at",
        # "modified_by",
    )
    readonly_fields = (
        "updated_at_link",
        "employee",
        "test_score",
        "training_class",
        "document",
        "document_preview",
        # "updated_at",
        # "modified_by",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"

@admin.register(TrainingClass)
class TrainingClassAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("instructor__email", "course__training_class_type", "location")
    list_display = (
        # "employee",
        "instructor",
        "course",
        "test_score",
        "date",
        "location",
        "document",
        "document_preview",
        "students_count",
    )
    list_editable = (
        "course",
        "test_score",
        "location",
        "document",
    )
    ordering = ("-date",)

    fields = [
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
    ]
    readonly_fields = (
        # "employee",
        "updated_at",
        "modified_by",
        "document_preview",
        "students_count",
    )

    list_filter = ("course",)

    inlines = [
        StudentInline,
    ]

    def students_count(self, obj):
        return obj.student_entries.count()

    students_count.short_description = "Students Count"

