'''Schedule video conversion and file cleanup after model changes.'''



import django_rq

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db import transaction

from ..models import Video
from .utils import convert_video_to_hls, delete_video_files


@receiver(post_save, sender=Video)
def video_post_save(sender, instance, created, **kwargs):
    '''Queue HLS conversion for a newly uploaded video after the database commit.'''
    if created and instance.video:
        queue = django_rq.get_queue('default', commit_mode="on_db_commit")
        queue.enqueue(convert_video_to_hls, video_id=instance.pk)
        
        

@receiver(post_delete, sender=Video)
def video_post_delete(sender, instance, **kwargs):
    ''' Schedule file cleanup after a video is deleted. '''
    video_id = instance.pk
    video_name = instance.video.name
    video_storage = instance.video.storage
    
    def cleanup():
        '''Delete the original upload and HLS files for the deleted video.'''
        delete_video_files(video_id, video_name, video_storage)
    
    transaction.on_commit(cleanup)
