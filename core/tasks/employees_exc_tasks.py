from celery import shared_task

from exchange.services.ExchangeApiService import ExchangeApiService


@shared_task(
    name="update_exc_contact_by_id_with_data",
    autoretry_for=(Exception,),  # Автоматически ретраить при любых исключениях
    retry_kwargs={'max_retries': 5, 'countdown': 60},  # До 5 повторов, с задержкой 60 сек
    retry_backoff=True,  # Экспоненциальное увеличение задержки между ретраями
    retry_jitter=True  # Добавляет случайную задержку для предотвращения одновременных повторов
)
def update_exc_contact_by_id_with_data_task(contact_exc_id, data):
    ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=contact_exc_id, data=data)
