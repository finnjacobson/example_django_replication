from celery import shared_task


@shared_task(
    name="update_from_privser",
    autoretry_for=(Exception,),  # Автоматически ретраить при любых исключениях
    retry_kwargs={'max_retries': 5, 'countdown': 60},  # До 5 повторов, с задержкой 60 сек
    retry_backoff=True,  # Экспоненциальное увеличение задержки между ретраями
    retry_jitter=True,  # Добавляет случайную задержку для предотвращения одновременных повторов
    rate_limit="100/10s" # жёсткое ограничение на 100 запросов в 10 секунд для всех воркеров
)
def update_from_privser_task(**kwargs):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact_id(
        contact_id=kwargs.get("contact_id"),
        ignore_diff_properties=kwargs.get("ignore_diff_properties", False)  # По умолчанию False
    )
