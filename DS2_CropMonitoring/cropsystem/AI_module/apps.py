from django.apps import AppConfig

class AiModuleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'AI_module'

    def ready(self):
        from .services import load_ai_models
        load_ai_models()