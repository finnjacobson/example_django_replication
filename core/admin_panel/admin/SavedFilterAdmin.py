from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.models import Saved_Filter


@admin.register(Saved_Filter)
class SavedFilterAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    list_per_page = 50
    search_fields = ("name", "params", "columns")
    list_display = (
        "id",
        "name",
        "order",
        "columns",
        "dashboard",
    )
    list_editable = (
        "name",
        "order",
        "dashboard",
    )
    ordering = ("-dashboard", "order",)

    fields = [
        "name",
        "order",
        "columns",
        "dashboard",
    ]
    readonly_fields = ()

    list_filter = ("name", "order", "dashboard")
