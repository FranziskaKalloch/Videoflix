'''Require a non-null unique username for each user.'''


from django.db import migrations, models


class Migration(migrations.Migration):

    '''Require a non-null unique username for each user.'''
    dependencies = [
        ('accounts', '0005_user_username'),
    ]

    operations = [
        migrations.AlterField(
            model_name='user',
            name='username',
            field=models.CharField(max_length=254, unique=True),
        ),
    ]
