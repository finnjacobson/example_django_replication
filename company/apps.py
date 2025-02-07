from django.apps import AppConfig

class MyAppConfig(AppConfig):
    name = "company"

    def ready(self):
        from .signals import signals_for_parameters