from celery import shared_task

@shared_task(name="update_from_privser")
def do_update_from_privser_task(contact, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact(contact, ignore_diff_properties)

@shared_task(name="update_from_privser_by_email")
def do_update_from_privser_by_email_task(contact_email, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact_email(contact_email, ignore_diff_properties)
