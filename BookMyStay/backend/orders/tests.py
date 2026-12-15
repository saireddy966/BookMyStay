from datetime import datetime, time, timedelta
from decimal import Decimal
from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from rooms.models import Room
from users.models import User
from .models import Order

PASSWORD = 'TestPass!8376'


class BookingFlowTests(APITestCase):
    def register(self, name, role):
        result = self.client.post('/api/users/register/', {
            'username': name, 'email': f'{name}@example.test', 'password': PASSWORD, 'user_type': role,
        })
        self.assertEqual(result.status_code, 201, result.data)
        client = APIClient()
        login = client.post('/api/users/login/', {'username': name, 'password': PASSWORD})
        self.assertEqual(login.status_code, 200, login.data)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return client, login.data

    def test_guest_host_end_to_end(self):
        host, _ = self.register('owner', 'host')
        rival, _ = self.register('rival', 'host')
        guest, _ = self.register('traveller', 'guest')
        other, _ = self.register('visitor', 'guest')

        payload = {'title': 'Garden Room', 'hotel': 'Fern House', 'city': 'Goa',
                   'description': 'Garden outlook', 'price': '1250.00', 'rating': '4.5'}
        self.assertEqual(guest.post('/api/rooms/', payload).status_code, 403)
        created = host.post('/api/rooms/', payload)
        self.assertEqual(created.status_code, 201, created.data)
        room_id = created.data['id']
        room_url = f'/api/rooms/{room_id}/'
        self.assertEqual(rival.patch(room_url, {'price': '1.00'}).status_code, 403)
        self.assertEqual(host.patch(room_url, {'price': '1500.00'}).status_code, 200)
        self.assertEqual(self.client.get(room_url).status_code, 200)
        self.assertEqual(self.client.get('/api/rooms/?search=Fern&city=Goa&min_price=1400&max_price=1600&min_rating=4&ordering=price').data['results'][0]['id'], room_id)
        self.assertEqual(self.client.get('/api/rooms/?min_rating=10').status_code, 400)
        self.assertEqual(len(host.get('/api/host/rooms/').data), 1)
        self.assertEqual(rival.get('/api/host/rooms/').data, [])
        self.assertEqual(self.client.get('/api/cart/').status_code, 401)
        self.assertEqual(host.get('/api/cart/').status_code, 403)

        self.assertEqual(guest.post('/api/cart/add/', {'room': room_id, 'quantity': 0}).status_code, 400)
        item = guest.post('/api/cart/add/', {'room': room_id, 'quantity': 1})
        self.assertEqual(item.status_code, 201, item.data)
        item_url = f"/api/cart/items/{item.data['id']}/"
        self.assertEqual(other.patch(item_url, {'quantity': 2}).status_code, 404)
        self.assertEqual(guest.patch(item_url, {'quantity': 31}).status_code, 400)
        self.assertEqual(guest.patch(item_url, {'quantity': 2}).status_code, 200)
        self.assertEqual(guest.get('/api/cart/').data['total_price'], '3000.00')
        self.assertEqual(guest.get('/api/cart/').data['items'][0]['quantity'], 2)
        self.assertEqual(other.get('/api/cart/').data['items'], [])
        self.assertEqual(guest.delete(item_url).status_code, 204)
        self.assertEqual(guest.post('/api/cart/add/', {'room': room_id, 'quantity': 2}).status_code, 201)

        checkout = {'check_in': str(timezone.localdate() + timedelta(days=2)),
                    'address': '10 Example Street', 'total_price': '1.00', 'meal_plan': 'breakfast'}
        booking = guest.post('/api/orders/checkout/', checkout)
        self.assertEqual(booking.status_code, 201, booking.data)
        booking_id = booking.data['id']
        booking_url = f'/api/orders/{booking_id}/'
        self.assertEqual(guest.get(booking_url).data['total_price'], '3000.00')
        self.assertEqual(Order.objects.get(pk=booking_id).total_price, Decimal('3000.00'))
        self.assertEqual(booking.data['meal_plan'], 'breakfast')
        self.assertEqual(booking.data['payment']['payment_status'], 'unpaid')
        self.assertEqual(guest.get('/api/orders/').data[0]['id'], booking_id)
        self.assertEqual(other.get(booking_url).status_code, 404)
        self.assertEqual(other.post(booking_url + 'cancel/').status_code, 404)
        self.assertEqual(guest.get('/api/cart/').data['items'], [])

        other.post('/api/cart/add/', {'room': room_id, 'quantity': 1})
        self.assertEqual(other.post('/api/orders/checkout/', checkout).status_code, 400)
        self.assertEqual(len(other.get('/api/cart/').data['items']), 1)
        line = host.get('/api/host/orders/').data[0]
        self.assertEqual(line['status'], 'pending')
        self.assertEqual(line['customer'], 'traveller')
        self.assertEqual(rival.get('/api/host/orders/').data, [])
        self.assertEqual(host.get('/api/host/dashboard/').data['counts']['pending'], 1)
        line_url = f"/api/host/orders/{line['id']}/"
        self.assertEqual(rival.patch(line_url, {'status': 'confirmed'}).status_code, 404)
        self.assertEqual(guest.get('/api/host/dashboard/').status_code, 403)
        self.assertEqual(host.patch(line_url, {'status': 'completed'}).status_code, 400)
        self.assertEqual(host.patch(line_url, {'status': 'confirmed'}).status_code, 200)
        self.assertEqual(host.get('/api/host/dashboard/').data['sales'], '3000.00')
        self.assertEqual(host.get('/api/host/dashboard/').data['counts']['pending'], 0)
        self.assertEqual(guest.get(booking_url).data['status'], 'confirmed')
        self.assertEqual(guest.post(booking_url + 'cancel/').data['status'], 'cancelled')
        self.assertEqual(guest.post(booking_url + 'cancel/').status_code, 400)
        second_booking = other.post('/api/orders/checkout/', checkout)
        self.assertEqual(second_booking.status_code, 201)
        second_line = second_booking.data['items'][0]['id']
        self.assertEqual(host.patch(f'/api/host/orders/{second_line}/', {'status': 'delivered'}).status_code, 200)
        self.assertEqual(other.get(f"/api/orders/{second_booking.data['id']}/").data['status'], 'delivered')
        sales = host.get('/api/host/dashboard/').data['daily_sales']
        self.assertEqual(len(sales), 7)
        self.assertTrue(all(row['total'] == '0.00' for row in sales[:-1]))
        self.assertEqual(host.delete(room_url).status_code, 204)
        self.assertEqual(self.client.get(room_url).status_code, 404)
        self.assertEqual(guest.get(booking_url).data['items'][0]['room_title'], 'Garden Room')

    def test_jwt_and_role_validation(self):
        profile, tokens = self.register('traveller', 'guest')
        self.assertTrue(User.objects.get(username='traveller').check_password(PASSWORD))
        self.assertEqual(profile.get('/api/users/me/').data['user_type'], 'guest')
        self.assertEqual(self.client.post('/api/users/register/', {
            'username': 'fakeadmin', 'email': 'fake@example.test', 'password': PASSWORD, 'user_type': 'admin',
        }).status_code, 400)
        self.assertEqual(self.client.post('/api/users/login/', {
            'username': 'traveller', 'password': 'incorrect',
        }).status_code, 401)
        refresh = self.client.post('/api/users/refresh/', {'refresh': tokens['refresh']})
        self.assertEqual(refresh.status_code, 200, refresh.data)
        self.assertEqual(profile.post('/api/users/logout/', {'refresh': refresh.data['refresh']}).status_code, 205)
        self.assertEqual(self.client.post('/api/users/refresh/', {'refresh': refresh.data['refresh']}).status_code, 401)

    def test_room_photo_upload(self):
        host, _ = self.register('owner', 'host')
        image = BytesIO()
        Image.new('RGB', (8, 8)).save(image, format='PNG')
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = host.post('/api/rooms/', {
                'title': 'Suite', 'hotel': 'Example Hotel', 'city': 'Goa',
                'description': 'A suite', 'price': '100.00',
                'image': SimpleUploadedFile('suite.png', image.getvalue(), content_type='image/png'),
            }, format='multipart')
            self.assertEqual(response.status_code, 201, response.data)
            self.assertIn('/media/rooms/suite', response.data['photo'])
            self.assertTrue(Room.objects.get(pk=response.data['id']).image.storage.exists(
                Room.objects.get(pk=response.data['id']).image.name
            ))

    def test_admin_sections(self):
        admin = User.objects.create_superuser(username='admin', email='admin@example.test', password=PASSWORD)
        self.assertEqual(admin.user_type, 'admin')
        self.client.force_login(admin)
        for url in ('/admin/', '/admin/users/user/', '/admin/rooms/room/', '/admin/orders/order/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    @override_settings(MAIN_HOST_USERNAME='saireddy906')
    def test_main_host_can_see_and_confirm_other_host_booking_with_same_reference(self):
        owner, _ = self.register('propertyowner', 'host')
        rival, _ = self.register('otherowner', 'host')
        guest, _ = self.register('traveller', 'guest')
        main_user = User.objects.create_user(username='saireddy906', email='coordinator@example.test', user_type='host')
        main = APIClient()
        main.force_authenticate(user=main_user)
        room = owner.post('/api/rooms/', {
            'title': 'Garden Room', 'hotel': 'Fern House', 'city': 'Goa',
            'description': 'Garden outlook', 'price': '1250.00',
        })
        guest.post('/api/cart/add/', {'room': room.data['id'], 'quantity': 1})
        checkout = {'check_in': str(timezone.localdate() + timedelta(days=2)),
                    'address': '10 Example Street', 'payment_method': 'upi_at_property'}
        invalid = guest.post('/api/orders/checkout/', {**checkout, 'payment_method': 'online_card'})
        self.assertEqual(invalid.status_code, 400)
        receipt = guest.post('/api/orders/checkout/', checkout)
        self.assertEqual(receipt.status_code, 201, receipt.data)
        booking_id = receipt.data['id']
        ref = f'BMS-{booking_id:06d}'
        self.assertEqual(receipt.data['booking_reference'], ref)
        self.assertEqual(receipt.data['payment']['method_label'], 'UPI at property')
        self.assertEqual(receipt.data['payment']['payment_status'], 'unpaid')
        self.assertEqual(main.get('/api/host/dashboard/').data['counts']['pending'], 1)
        self.assertEqual(rival.get('/api/host/orders/').data, [])
        request = main.get('/api/host/orders/').data[0]
        self.assertEqual(request['booking_reference'], ref)
        self.assertEqual(request['payment_method'], 'UPI at property')
        self.assertFalse(request['is_owner'])
        line_url = f"/api/host/orders/{request['id']}/"
        self.assertEqual(main.patch(line_url, {'status': 'cancelled'}).status_code, 403)
        self.assertEqual(main.patch(line_url, {'status': 'confirmed'}).status_code, 200)
        self.assertEqual(main.get('/api/host/dashboard/').data['counts']['pending'], 0)
        self.assertEqual(owner.get('/api/host/orders/').data[0]['status'], 'confirmed')
        guest_booking = guest.get(f'/api/orders/{booking_id}/').data
        self.assertEqual((guest_booking['booking_reference'], guest_booking['status']), (ref, 'confirmed'))

        for account, expected in (
            (main, (1, 1, '1250.00', '1250.00')),
            (owner, (1, 1, '1250.00', '1250.00')),
            (rival, (0, 0, '0.00', '0.00')),
        ):
            metrics = account.get('/api/host/dashboard/').data
            self.assertEqual(tuple(metrics[key] for key in ('rooms', 'booked_stays', 'sales', 'weekly_sales')), expected)

        self.assertEqual(owner.delete(f"/api/rooms/{room.data['id']}/").status_code, 204)
        self.assertEqual(main.get('/api/host/dashboard/').data['rooms'], 0)
        first_day = timezone.localdate() - timedelta(days=6)
        start = datetime.combine(first_day, time.min, tzinfo=timezone.get_current_timezone())
        Order.objects.filter(pk=booking_id).update(created_at=start)
        dashboard = main.get('/api/host/dashboard/').data
        self.assertEqual(len(dashboard['daily_sales']), 7)
        self.assertEqual(dashboard['daily_sales'][0], {'date': first_day.isoformat(), 'total': '1250.00'})
        self.assertTrue(all(day['total'] == '0.00' for day in dashboard['daily_sales'][1:]))
        Order.objects.filter(pk=booking_id).update(created_at=start - timedelta(seconds=1))
        self.assertEqual(main.get('/api/host/dashboard/').data['weekly_sales'], '0.00')
        self.assertEqual(guest.post(f'/api/orders/{booking_id}/cancel/').status_code, 200)
        metrics = main.get('/api/host/dashboard/').data
        self.assertEqual((metrics['booked_stays'], metrics['sales'], metrics['counts']['cancelled']), (0, '0.00', 1))

    def test_guest_booking_numbers_start_at_one_and_are_never_reused(self):
        host, _ = self.register('owner', 'host')
        first, _ = self.register('firstguest', 'guest')
        second, _ = self.register('secondguest', 'guest')
        room = host.post('/api/rooms/', {
            'title': 'Garden Room', 'hotel': 'Fern House', 'city': 'Goa',
            'description': 'Garden outlook', 'price': '1250.00',
        })
        self.assertEqual(room.status_code, 201)

        def book(client, days):
            self.assertEqual(client.post('/api/cart/add/', {'room': room.data['id'], 'quantity': 1}).status_code, 201)
            response = client.post('/api/orders/checkout/', {
                'check_in': str(timezone.localdate() + timedelta(days=days)),
                'address': '10 Example Street',
            })
            self.assertEqual(response.status_code, 201, response.data)
            return response.data

        first_order = book(first, 3)
        second_guest_order = book(second, 4)
        self.assertEqual(first_order['booking_number'], 1)
        self.assertEqual(second_guest_order['booking_number'], 1)
        self.assertNotEqual(first_order['booking_reference'], second_guest_order['booking_reference'])
        self.assertEqual(book(first, 5)['booking_number'], 2)
        Order.objects.get(pk=first.get('/api/orders/').data[0]['id']).delete()
        self.assertEqual(book(first, 6)['booking_number'], 3)
        self.assertEqual([row['booking_number'] for row in first.get('/api/orders/').data], [3, 1])
