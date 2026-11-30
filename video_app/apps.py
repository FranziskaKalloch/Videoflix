from django.apps import AppConfig


class VideoAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'video_app'
    
    def ready(self): # Django ruft diese Methode auf, nachdem alle App-Konfigurationen und Modelle geladen sind.“
        from video_app.api.signals import video_post_save # hier wird die FUnktion video_post_save importiert