'''Configure the video application and register its signal handlers.'''

from django.apps import AppConfig


class VideoAppConfig(AppConfig):
    '''Configure the video application and its startup hooks.'''
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'video_app'
    
    def ready(self): # Django ruft diese Methode auf, nachdem alle App-Konfigurationen und Modelle geladen sind.“
        '''Import video signal handlers once Django has loaded the application.'''
        from video_app.api.signals import video_post_save # hier wird die FUnktion video_post_save importiert