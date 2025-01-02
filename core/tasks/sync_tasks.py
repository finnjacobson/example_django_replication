from celery import shared_task

@shared_task(name="add_sync_to_db")
def add_sync_to_db_task(email, changed_properties_privser, changed_properties_exchange):
    from synchronization.services.SyncService import SyncService
    return SyncService.handle_changed_properties(
            email=email,
            changed_properties_privser=changed_properties_privser,
            changed_properties_exchange=changed_properties_exchange
        )

