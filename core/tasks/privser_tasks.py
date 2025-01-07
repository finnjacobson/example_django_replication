from celery import shared_task

@shared_task(name="update_from_privser")
def update_from_privser_task(contact_response, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact(contact_response, ignore_diff_properties)

@shared_task(name="update_from_privser_by_email")
def update_from_privser_by_email_task(contact_email, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact_email(contact_email, ignore_diff_properties)
