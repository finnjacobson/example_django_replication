from celery import shared_task

from synchronization.services.SyncDeliveryService import SyncDeliveryService


@shared_task(
    name="handle_sync_delivery_log",
    autoretry_for=(Exception,),  # Автоматически ретраить при любых исключениях
    retry_kwargs={'max_retries': 5, 'countdown': 20},  # До N повторов, с задержкой N сек
    retry_backoff=True,  # Экспоненциальное увеличение задержки между ретраями
    retry_jitter=True  # Добавляет случайную задержку для предотвращения одновременных повторов
)
def handle_sync_delivery_log_task(sync_delivery_logs_id):
    SyncDeliveryService.handle_sync_delivery_log(sync_delivery_logs_id)
