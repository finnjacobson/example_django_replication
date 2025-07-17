from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter

from dispatch.models.VehicleCheckout import VehicleCheckout


@admin.register(VehicleCheckout)
class VehicleCheckoutAdmin(admin.ModelAdmin):
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    list_per_page = 100
    search_fields = ("license_plate",)
    autocomplete_fields = ("truck", "employee",)

    list_display_links = ("created_at", "updated_at",)

    list_display = (
        # "__str__",
        "truck",
        "employee",
        "status",
        "milage",
        "license_plate",
        "picture_front_preview",
        "picture_rear_preview",
        "picture_driver_side_preview",
        "picture_passenger_side_preview",
        "updated_at",
        "created_at",
    )
    list_editable = (
        "status",
        "milage",
        "license_plate",
    )
    ordering = ("-updated_at",)

    fields = (
        "truck",
        "employee",
        "status",
        "milage",
        "license_plate",
        ("picture_front", "picture_front_preview"),
        ("picture_rear", "picture_rear_preview"),
        ("picture_driver_side", "picture_driver_side_preview"),
        ("picture_passenger_side", "picture_passenger_side_preview"),
        ("created_at", "updated_at"),
    )
    readonly_fields = (
        "picture_front_preview",
        "picture_rear_preview",
        "picture_driver_side_preview",
        "picture_passenger_side_preview",
        "created_at",
        "updated_at",
    )

    list_filter = (
        ("employee", RelatedOnlyFieldListFilter),
        ("truck", RelatedOnlyFieldListFilter),
        "status",
    )

    class Media:
        css = {
            "all": (
                "custom_modal/custom_modal.css",
            )
        }
        js = (
            "custom_modal/custom_modal.js",
        )
