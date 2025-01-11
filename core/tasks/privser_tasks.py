from celery import shared_task

@shared_task(name="update_from_privser")
def update_from_privser_task(contact_id=None, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact_id(contact_id, ignore_diff_properties)
