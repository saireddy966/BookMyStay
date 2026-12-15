from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('users', '0001_initial')]

    operations = [
        migrations.AddField(
            model_name='user',
            name='last_booking_number',
            field=models.PositiveIntegerField(default=0, editable=False),
        ),
    ]
