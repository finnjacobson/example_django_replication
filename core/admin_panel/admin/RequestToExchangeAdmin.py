from django.contrib import admin
from exchange.models import Request_To_Exchange, Contacts_Prop_Logs
from django.utils.html import format_html

class ContactsPropInline(admin.TabularInline):  #admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False

    model = Contacts_Prop_Logs
    fields = (
        "body",
        "status_code",
        "updated_at",
    )
    readonly_fields = (
        # "contacts",
        # "changed_properties",
        # "errors",
        # "status_code",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["-id"]

@admin.register(Request_To_Exchange)
class RequestToExchangeAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def preview_link(self, obj):
        return format_html(
            '<a target="_blank" class="button" href="/request/to/exchange/{}/preview">Preview</a>',
            obj.id
        )
    preview_link.short_description = "Preview"

    def execute_link(self, obj):
        return format_html(
            '<a class="button" style="background: var(--delete-button-bg);" href="/request/to/exchange/{}/execute">Execute</a>',
            obj.id
        )
    preview_link.short_description = "Preview"
    execute_link.short_description = "Execute"

    inlines = [ContactsPropInline]

    list_per_page = 100
    search_fields = ("email",)
    list_display = (
        "id",
        "email",
        # "request",
        "errors",
        "status_code",
        "updated",
        "preview_link",
        "execute_link"
    )
    ordering = ("-updated",)

    list_editable = ("status_code",)

    fields = [
        "id",
        # "email",
        "request",
        "errors",
        "critical",
        "status_code",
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
    list_filter = ("status_code",)

    # def formatted_updated_at(self, obj):
    #     return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")
    #
    # formatted_updated_at.short_description = "Updated At"  # Заголовок колонки