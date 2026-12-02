'''Define stored videos and their descriptive metadata.'''

from django.db import models
from django.conf import settings

class Video(models.Model):
    '''Store an uploaded video with its owner, metadata, and creation time.'''
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.FileField()
    title = models.CharField(max_length=255)
    description = models.TextField()
    thumbnail_url = models.URLField()
    category = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)