import json

from django.contrib import admin
from django.utils import formats

from synchronization.models.Sync import Sync
from synchronization.models.SyncParameters import Sync_Parameters


class SyncParametersInline(admin.TabularInline):  #admin.StackedInline
    def has_add_permission(self, request, obj=None):
        return False


    def related_exchange_property(self, obj):
        if obj.privser_custom_fields and hasattr(obj.privser_custom_fields, 'exchange_property'):
            if obj.privser_custom_fields.exchange_property:
                return obj.privser_custom_fields.exchange_property
            else:
                return "-"

        return "-"
    related_exchange_property.short_description = "Exchange Property"

    def custom_column(self, obj):
        values = []
        if obj.exchange_property_not_found:
            values.append(f"exchange: {obj.exchange_property_not_found}")
        if obj.privser_property_not_found:
            values.append(f"privser: {obj.privser_property_not_found}")
        if obj.body:
            values.append(json.dumps(obj.body, ensure_ascii=False))
        return ", ".join(values)
    custom_column.short_description = "Errors"

    model = Sync_Parameters
    fields = (
        "id",
        "privser_custom_fields",
        "privser_apply",
        "privser_datetime",
        "privser_value",
        "exchange_value",
        "exchange_datetime",
        "exchange_apply",
        "related_exchange_property",
        # "exchange_property_not_found",
        # "privser_property_not_found",
        # "body",
        "custom_column",
    )
    readonly_fields = (
        "id",
        "privser_custom_fields",
        "privser_value",
        "exchange_value",
        "privser_datetime",
        "exchange_datetime",
        "related_exchange_property",
        # "exchange_property_not_found",
        # "privser_property_not_found",
        # "body",
        "custom_column",
    )


    # extra = 0
    # can_delete = True
    ordering = ["id"]

@admin.register(Sync)
class SyncAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    inlines = [SyncParametersInline]

    def refresh_link(self, obj):
        return format_html(
            '<a class="button" style="background: var(--button-bg);" href="/admin/update/contact/from/privser/{}">Refresh</a>',
            obj.email
        )
    refresh_link.short_description = "Refresh from Privser"

    list_per_page = 500
    search_fields = ("id", "email")
    list_display = (
        "email",
        "updated_at",
        "status_code",
        "refresh_link",
    )
    ordering = ("-updated_at",)

    fields = [
        "email",
        "refresh_link",
        "status_code",
        ("created_at", "updated_at")
    ]
    readonly_fields = (
        "email",
        "refresh_link",
        "created_at",
        "updated_at"
    )

    list_editable = ("status_code",)
    list_filter = ("status_code",)

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = "Updated At"
