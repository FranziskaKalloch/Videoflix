'''Remove the username field from the user model.'''


from django.db import migrations


class Migration(migrations.Migration):

    '''Remove the username field from the user model.'''
    dependencies = [
        ('accounts', '0003_restore_user_username'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='user',
            name='username',
        ),
    ]
