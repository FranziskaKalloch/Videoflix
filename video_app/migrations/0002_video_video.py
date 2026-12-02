'''Add the uploaded video file field to the video model.'''


from django.db import migrations, models


class Migration(migrations.Migration):

    '''Add the uploaded video file field to the video model.'''
    dependencies = [
        ('video_app', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='video',
            name='video',
            field=models.FileField(default='', upload_to=''),
            preserve_default=False,
        ),
    ]
