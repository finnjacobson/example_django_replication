from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from company.models.Employees import Course, TrainingClass


class TrainingClassInline(admin.TabularInline):
    model = TrainingClass
    fields = (
        "updated_at_link",
        "modified_by",
        "instructor",
        "course",
        "test_score",
        "inperson_component",
        "online_component",
        "location",
        # "is_primary",
    )
    readonly_fields = (
        "updated_at_link",
        "modified_by",
        "instructor",
        # "course",
        # "test_score",
        # "inperson_component",
        # "online_component",
        # "location",
        # "is_primary",
    )
    extra = 0
    can_delete = True
    ordering = ["-updated_at"]

    def updated_at_link(self, instance):
        url = reverse('admin:%s_%s_change' % (instance._meta.app_label, instance._meta.model_name), args=[instance.id])
        return format_html('<a href="{}">{}</a>', url, instance.updated_at.strftime('%Y-%m-%d %H:%M:%S'))

    updated_at_link.short_description = "Updated At"

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("training_class_type", "governing_body")
    list_display = (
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

    inlines = [
        TrainingClassInline,
    ]