from django.db import migrations, models


def number_existing_bookings(apps, schema_editor):
    Order = apps.get_model('orders', 'Order')
    User = apps.get_model('users', 'User')
    database = schema_editor.connection.alias
    orders = Order.objects.using(database)
    users = User.objects.using(database)
    guest_ids = orders.order_by('user_id').values_list('user_id', flat=True).distinct()
    for guest_id in guest_ids.iterator():
        total = 0
        for total, order_id in enumerate(
            orders.filter(user_id=guest_id).order_by('created_at', 'pk').values_list('pk', flat=True),
            start=1,
        ):
            orders.filter(pk=order_id).update(booking_number=total)
        users.filter(pk=guest_id).update(last_booking_number=total)


class Migration(migrations.Migration):
    dependencies = [('orders', '0004_alter_payment_payment_method'), ('users', '0002_user_last_booking_number')]

    operations = [
        migrations.AddField(
            model_name='order', name='booking_number',
            field=models.PositiveIntegerField(editable=False, null=True),
        ),
        migrations.RunPython(number_existing_bookings, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='order', name='booking_number',
            field=models.PositiveIntegerField(editable=False),
        ),
        migrations.AddConstraint(
            model_name='order',
            constraint=models.UniqueConstraint(fields=('user', 'booking_number'), name='unique_guest_booking_number'),
        ),
        migrations.AddConstraint(
            model_name='order',
            constraint=models.CheckConstraint(condition=models.Q(booking_number__gt=0), name='positive_guest_booking_number'),
        ),
    ]
