from django.contrib import admin
from django.db import models
from django.utils.html import format_html

from company.models import Employees
from core.utils import model_directory_path
from dispatch.models.Dispatch import Truck

CHK_STATUS = [
    ("Checkout", "Checkout"),
    ("Returning", "Returning"),
]


class VehicleCheckout(models.Model):
    truck = models.ForeignKey(Truck, on_delete=models.SET_NULL, related_name="vehicle_checkout_entries", null=True, blank=True)
    employee = models.ForeignKey(Employees, on_delete=models.SET_NULL, related_name="vehicle_checkout_entries", null=True, blank=True)

    milage = models.IntegerField(blank=True, null=True)
    license_plate = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(
        max_length=25,
        choices=CHK_STATUS,
        blank=False,
        null=False,
        default="Checkout",
    )

    picture_front = models.ImageField(upload_to=model_directory_path, blank=True, null=True)
    picture_rear = models.ImageField(upload_to=model_directory_path, blank=True, null=True)
    picture_driver_side = models.ImageField(upload_to=model_directory_path, blank=True, null=True)
    picture_passenger_side = models.ImageField(upload_to=model_directory_path, blank=True, null=True)

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @admin.display(description="Front")
    def picture_front_preview(self):
        if self.picture_front:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px;" /></a>',
                self.picture_front.url,
                self.picture_front.url,
            )
        return "No Image"

    @admin.display(description="Rear")
    def picture_rear_preview(self):
        if self.picture_rear:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px;" /></a>',
                self.picture_rear.url,
                self.picture_rear.url,
            )
        return "No Image"

    @admin.display(description="Driver Side")
    def picture_driver_side_preview(self):
        if self.picture_driver_side:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px;" /></a>',
                self.picture_driver_side.url,
                self.picture_driver_side.url,
            )
        return "No Image"

    @admin.display(description="Passenger Side")
    def picture_passenger_side_preview(self):
        if self.picture_passenger_side:
            return format_html(
                '<a href="{}" target="_blank"><img src="{}" style="max-height: 80px; max-width: 80px;" /></a>',
                self.picture_passenger_side.url,
                self.picture_passenger_side.url,
            )
        return "No Image"

    class Meta:
        verbose_name = "Vehicle Checkout"
        verbose_name_plural = "Vehicle Checkouts"

    def __str__(self):
        truck_str = str(self.truck) if self.truck else "Unknown Truck"
        employee_str = str(self.employee) if self.employee else "Unknown Employee"
        return f"{employee_str} — {truck_str} — {self.created_at.strftime('%Y-%m-%d %H:%M')}"
