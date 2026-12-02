'''Register uploaded videos with the Django admin.'''

from django.contrib import admin

from .models import Video

admin.site.register(Video)