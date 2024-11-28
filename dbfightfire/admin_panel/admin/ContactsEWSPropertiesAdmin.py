from django.contrib import admin
from dbfightfire.models import Contacts_EWS_Properties
from django.utils import formats

@admin.register(Contacts_EWS_Properties)
class ContactsEWSPropertiesAdmin(admin.ModelAdmin):
    list_per_page = 100
    search_fields = ('property_name',)
    list_display = (
        'property_name',
        'property_type',
        # 'property_tag',
        # 'property_set_id',
        'visibility',
    )
    ordering = ('property_name',)

    list_editable = ('visibility',)

    fields = [
        'property_name',
        'property_type',
        # 'property_tag',
        # 'property_set_id',
        'visibility',
        'updated_at'
    ]
    readonly_fields = (
        'updated_at',
    )

    # list_filter = ('status_code', 'email')
    list_filter = ('visibility','property_type')

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'  # Заголовок колонки