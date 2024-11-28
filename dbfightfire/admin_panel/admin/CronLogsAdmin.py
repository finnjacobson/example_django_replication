from django.contrib import admin
from dbfightfire.models import Cron_Logs
from django.utils import formats

@admin.register(Cron_Logs)
class CronLogsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    search_fields = ('body',)
    list_display = (
        'body',
    )
    ordering = ('-id',)

    fields = [
        'body',
    ]
    readonly_fields = (
        'updated_at',
    )

    # list_filter = ('status_code', 'email')

    def formatted_updated_at(self, obj):
        return formats.date_format(obj.updated_at, format="SHORT_DATETIME_FORMAT")

    formatted_updated_at.short_description = 'Updated At'