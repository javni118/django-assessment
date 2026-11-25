from django.apps import AppConfig


class SignalsAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'signals_app'

    def ready(self):
        # Import signals to ensure receivers are connected
        import signals_app.signals
