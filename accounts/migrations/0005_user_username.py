'''Add a nullable unique username field to the user model.'''


from django.db import migrations, models


class Migration(migrations.Migration):

    '''Add a nullable unique username field to the user model.'''
    dependencies = [
        ('accounts', '0004_remove_user_username'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='username',
            field=models.CharField(max_length=254, null=True, unique=True),
        ),
    ]
