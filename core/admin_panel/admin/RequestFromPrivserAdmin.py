from django.contrib import admin
from privser.models import Request_From_Privser

@admin.register(Request_From_Privser)
class RequestFromPrivserAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    list_per_page = 100
    search_fields = ("email",)
    list_display = (
        "id",
        "email",
        # "request",
        "errors",
        # "status_code",
        "updated",
    )
    ordering = ("-updated",)

    # list_editable = ("status_code",)

    fields = [
        "id",
        # "email",
        "request",
        "errors",
        "critical",
        # "status_code",
        ("created", "updated")
    ]
    readonly_fields = (
        "id",
        "email",
        "request",
        "created",
        "updated"
    )

    # list_filter = ("status_code", "email")
    # list_filter = ("status_code",)

    # def formatted_updated_at(self, obj):
    #     return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")
    #
    # formatted_updated_at.short_description = "Updated At"  # Заголовок колонки