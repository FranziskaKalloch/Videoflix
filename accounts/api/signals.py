'''Provide an unconnected example of a model creation signal handler.'''

# Was sind Signals?


from django.db.models.signals import post_save


def create_lecture(sender, instance, created, **kwargs):
    '''Print a creation message when invoked for a newly created object.'''
    if created:
        print('New object created')
        

# Signal definieren
# post_save.connect(create_lecture, sender=Lecture)