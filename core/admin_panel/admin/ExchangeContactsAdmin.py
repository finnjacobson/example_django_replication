from django.contrib import admin
from privser.models import Exchange_Contacts_To_Privser_Logs
from exchange.models import Exchange_Contacts
from django.utils import formats

class ExchangecontactstoPrivserLogsInline(admin.TabularInline):  #admin.StackedInline
    model = Exchange_Contacts_To_Privser_Logs
    fields = (
        "changed_properties",
        "body",
        "status_code",
        "updated_at",
    )
    readonly_fields = (
        "changed_properties",
        "body",
        "status_code",
        "updated_at",
    )
    extra = 0
    can_delete = False
    ordering = ["-updated_at"]

@admin.register(Exchange_Contacts)
class ExchangeContactsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False
    # Уберу это, а то сохраняются все связи вместе с основным обьектом.
    # inlines = [ExchangecontactstoPrivserLogsInline]

    list_per_page = 100
    search_fields = ("email", "last_modified_name")
    list_display = (
        "email",
        "changed_properties",
        "last_modified_name",
        "last_modified_time",
        "status_code",
        "updated_at"
    )
    ordering = ("-last_modified_time",)

    list_editable = ("status_code",)

    fields = [
        # "email",
        "contact_id",
        "changed_properties",
        "properties",
        "last_modified_name",
        "last_modified_time",
        "status_code",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "email",
        "contact_id",
        "last_modified_name",
        "last_modified_time",
        "created_at",
        "updated_at"
    )

    # list_filter = ("status_code", "email")
    list_filter = ("status_code",)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"  # Заголовок колонки