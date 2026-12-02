'''Provide an unconnected example of a model creation signal handler.'''

from django.db.models.signals import post_save


def create_lecture(sender, instance, created, **kwargs):
    '''Print a creation message when invoked for a newly created object.'''
    if created:
        print('New object created')
