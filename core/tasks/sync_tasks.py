# from celery import shared_task
#
#
# @shared_task(name="add_sync_to_db")
# def add_sync_to_db_task(contact_exchange_id: str = None, contact_privser_id: str = None, changed_properties_privser: dict = None, changed_properties_exchange: dict = None):
#     from synchronization.services.SyncService import SyncService
#     return SyncService.handle_changed_properties(
#         contact_exchange_id=contact_exchange_id,
#         contact_privser_id=contact_privser_id,
#         changed_properties_privser=changed_properties_privser,
#         changed_properties_exchange=changed_properties_exchange
#     )
