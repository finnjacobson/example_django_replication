from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import Course, TrainingClass


class TrainingClassInline(admin.TabularInline):
    model = TrainingClass
    fields = (
        "updated_at_link",
        "instructor",
        "course",
        "test_score",
        "date",
        "location",
        "students_count",
        # "modified_by",
    )
    readonly_fields = (
        "instructor",
        "updated_at_link",
        "modified_by",
        "students_count",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse("admin:%s_%s_change" % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%m/%d/%Y %H:%M'))

    updated_at_link.short_description = "Updated At"

    def students_count(self, obj):
        return obj.student_entries.count()

    students_count.short_description = "Students Count"


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("training_class_type", "governing_body")
    list_display = (
        # "updated_at",
        "training_class_type",
        "inperson_required",
        "governing_body",
        "classes_count",
        # "updated_at",
        # "modified_by",
    )
    list_editable = (
        # "training_class_type",
        "inperson_required",
        "governing_body",
    )
    fields = [
        "training_class_type",
        "inperson_required",
        "governing_body",
        "updated_at",
        "modified_by",
        "classes_count",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
        "classes_count",
    )

    list_filter = ("training_class_type", "inperson_required")

    inlines = [
        TrainingClassInline,
    ]

    def classes_count(self, obj):
        return obj.training_class_entries.count()

    classes_count.short_description = "Classes Count"

