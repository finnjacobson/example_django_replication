from django.contrib import admin

from company.models.Employees import Evaluation


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_per_page = 100
    search_fields = ("crew__fire__incident_name",)
    list_display = (
        "updated_at",
        "crew",
        "rated_by",
        "date",
        "hotline",
        "link_to_document",
        # "modified_by",
    )
    list_editable = (
        "crew",
        "rated_by",
        "date",
        "hotline",
    )
    ordering = ("crew",)

    fields = [
        "crew",
        "rated_by",
        "date",
        "hotline",
        "link_to_document",
        "updated_at",
        "modified_by",
    ]
    readonly_fields = (
        "updated_at",
        "modified_by",
    )

    list_filter = ("crew",)
