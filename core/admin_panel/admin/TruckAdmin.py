from django.contrib import admin
from django.contrib.admin import RelatedOnlyFieldListFilter

from dispatch.models.Dispatch import Truck
from dispatch.models.VehicleCheckout import VehicleCheckout


class VehicleCheckoutInline(admin.TabularInline):
    model = VehicleCheckout
    extra = 0
    readonly_fields = (
        # "__str__",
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
    fields = (
        # "__str__",
        "employee",
        "status",
        "milage",
        "license_plate",
        "picture_front_preview",
        "picture_rear_preview",
        "picture_driver_side_preview",
        "picture_passenger_side_preview",
        "updated_at",
    )
    can_delete = False
    show_change_link = True


@admin.register(Truck)
class TruckAdmin(admin.ModelAdmin):
    class Media:
        css = {
            "all": (
                "admin/css/light.css",
            )
        }
    # def has_add_permission(self, request):
    #     return False
    # def has_delete_permission(self, request, obj=None):
    #     return False

    inlines = [VehicleCheckoutInline]

    list_per_page = 100
    search_fields = ("key", "make", "model", "license_plate", "year", "vin_number", "serial_number", "color", "fuel_type", "registration_state")
    autocomplete_fields = ("equipment_group",)

    # list_display_links = ("updated_at",)


    list_display = (
        "__str__",
        "key",
        "model",
        "license_plate",
        # "serial_number",
        "owner",
        "year",
        "milage",
        # "passengers",
        "vin_number",
        "equipment_group",
        # "gvwr",
        "color",
        "fuel_type",
        # "insurance_expiration_date",
        # "registration_expiration_date",
        # "next_service_date",
        # "insurance_provider",
        "registration_state",

        # "picture_front_preview",
        # "picture_rear_preview",
        # "picture_driver_side_preview",
        # "picture_passenger_side_preview",
        "make",
        "status",
        "needs_maintenance",
        "notes",
        # "qr_code_preview",
        # "updated_at",
    )
    list_editable = (
        "model",
        "key",
        "license_plate",
        # "serial_number",
        "owner",
        "year",
        "milage",
        # "passengers",
        "vin_number",
        "equipment_group",
        # "gvwr",
        "color",
        "fuel_type",
        # "insurance_expiration_date",
        # "registration_expiration_date",
        # "next_service_date",
        # "insurance_provider",
        "registration_state",
        "make",
        "status",
        "needs_maintenance",
        # "notes",
    )
    ordering = ("-updated_at",)

    fields = (
        "key",
        "equipment_group",
        "model",
        "license_plate",
        "serial_number",
        "owner",
        "year",
        "milage",
        "passengers",
        "vin_number",
        "gvwr",
        "color",
        "fuel_type",
        "insurance_expiration_date",
        "registration_expiration_date",
        "next_service_date",
        "insurance_provider",
        "registration_state",
        "make",
        ("picture_front", "picture_front_preview"),
        ("picture_rear", "picture_rear_preview"),
        ("picture_driver_side", "picture_driver_side_preview"),
        ("picture_passenger_side", "picture_passenger_side_preview"),
        ("qr_code", "qr_code_preview"),
        "status",
        "needs_maintenance",
        "notes",
        "updated_at",
    )
    readonly_fields = (
        "picture_front_preview",
        "picture_rear_preview",
        "picture_driver_side_preview",
        "picture_passenger_side_preview",
        "qr_code_preview",
        "updated_at",
    )

    list_filter = (
        "owner",
        ("equipment_group", RelatedOnlyFieldListFilter),
        "model",
        "year",
        "color",
        "fuel_type",
        "registration_state",
        "make",
        "status",
        "needs_maintenance",
    )
