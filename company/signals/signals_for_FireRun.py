from django.db.models import Max
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction

from company.models import Employees, FireRun
from exchange.models import Contacts_Prop

from synchronization.services.SyncDeliveryService import SyncDeliveryService


def _sync_employee_last_firerun_date(employee_id: int) -> None:
    if not employee_id:
        return

    # changed: single aggregate query (fewer queries, no ORDER BY)
    # max_date =  (
    #     FireRun.objects
    #     .filter(employee_id=employee_id, start_date__isnull=False)
    #     .order_by("-start_date")
    #     .values_list("start_date", flat=True)
    #     .first()
    # )
    max_date = FireRun.objects.filter(
        employee_id=employee_id, start_date__isnull=False
    ).aggregate(m=Max("start_date"))["m"]

    # changed: no date -> nothing to sync (keeps current value intact)
    if not max_date:
        return

    # changed: safe fetch; do not crash the signal if employee is gone
    employee_instance = Employees.objects.filter(id=employee_id).first()
    if not employee_instance:
        return

    property_name = "Last Fire"
    contacts_prop_instance = Contacts_Prop.objects.get(property_name=property_name)
    SyncDeliveryService.do_sync_parameters(employee_instance, contacts_prop_instance, value=max_date, modified_by="sync_date_relations")


@receiver(post_save, sender=FireRun)
def sync_date_relations(sender, instance, **kwargs):
    # changed: defer until commit; prevents in-transaction reads
    employee_id = instance.employee_id
    transaction.on_commit(lambda: _sync_employee_last_firerun_date(employee_id))


@receiver(post_delete, sender=FireRun)
def sync_date_relations_on_delete(sender, instance, **kwargs):
    # changed: keep in sync on delete
    employee_id = instance.employee_id
    transaction.on_commit(lambda: _sync_employee_last_firerun_date(employee_id))
