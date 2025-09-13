from django.contrib import admin
from django.db import models
from django.utils.html import format_html

from core.utils import model_directory_path

STATUS_CHOICES = [
    ("send", "send"),
    ("processing", "processing"),
    ("completed", "completed"),
    ("unresolved", "unresolved"),
]

PRIORITY_LEVEL = [
    ("extreme", "extreme"),
    ("high", "high"),
    ("mid", "mid"),
    ("low", "low"),
]

# Запросы примеры:
#
# Все тикеты, прикреплённые к конкретному Dispatch:
# HelpTicket.objects.filter(dispatch=dispatch_instance)
#
# Все тикеты, прикреплённые к типу Dispatch:
# HelpTicket.objects.filter(dispatch__isnull=False)
#
# Все тикеты, где вообще есть привязка:
# HelpTicket.objects.filter(models.Q(employee__isnull=False) |
# models.Q(firerun__isnull=False) |
# models.Q(dispatch__isnull=False)
class HelpTicket(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField("Title", max_length=255)
    note = models.TextField("Note", blank=True, null=True)
    status = models.CharField("Status", max_length=50, choices=STATUS_CHOICES, default="send")
    priority = models.CharField("Priority level", max_length=50, choices=PRIORITY_LEVEL, default="mid")
    document = models.FileField("Document", upload_to=model_directory_path, blank=True, null=True)
    date_opened = models.DateTimeField("Date opened", blank=True, null=True)
    date_completed = models.DateTimeField("Date completed", blank=True, null=True)

    responsible_person = models.ForeignKey("company.Employees", on_delete=models.SET_NULL, null=True, blank=True, related_name="responsible_person_tickets", verbose_name="Responsible person")

    # <-- four target FKs (nullable) -->
    employee = models.ForeignKey("company.Employees", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_employee")
    crew = models.ForeignKey("company.Crew", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_crew")
    dispatch = models.ForeignKey("dispatch.Dispatch", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_dispatch")
    equipment_group = models.ForeignKey("dispatch.Equipment_group", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_equipment_group")
    saw = models.ForeignKey("dispatch.Saw", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_saw")
    radio = models.ForeignKey("dispatch.Radio", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_radio")
    phone = models.ForeignKey("dispatch.Phone", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_phone")
    truck = models.ForeignKey("dispatch.Truck", on_delete=models.CASCADE, null=True, blank=True, related_name="tickets_as_truck")

    created_by = models.ForeignKey("company.Employees", on_delete=models.SET_NULL, null=True, blank=True, related_name="created_tickets", verbose_name="Created by")
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["employee"]),
            models.Index(fields=["crew"]),
            models.Index(fields=["dispatch"]),
            models.Index(fields=["equipment_group"]),
            models.Index(fields=["saw"]),
            models.Index(fields=["radio"]),
            models.Index(fields=["phone"]),
            models.Index(fields=["truck"]),
            models.Index(fields=["status", "priority"]),
        ]

    def __str__(self):
        return f"{self.title}"

    @admin.display(description="Preview")
    def document_preview(self):
        if self.document:
            return format_html('<a href="{}" target="_blank">document</a>', self.document.url)
        return ""

    def get_attached(self):
        for name in ("employee", "crew", "dispatch", "equipment_group", "saw", "radio", "phone", "truck"):
            obj = getattr(self, name)
            if obj is not None:
                return name, obj
        return None, None
