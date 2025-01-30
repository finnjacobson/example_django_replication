from celery import shared_task

@shared_task(bind=True, name="update_from_privser", max_retries=5, default_retry_delay=30)
def update_from_privser_task(self, contact_id=None, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    try:
        return PrivserUpdatesService.update_all_fields_from_contact_id(contact_id, ignore_diff_properties)
    except Exception as exc:
        self.retry(exc=exc)
