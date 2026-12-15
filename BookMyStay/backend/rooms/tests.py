from io import BytesIO
from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from users.models import User
from .models import Room


class RoomSearchTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        host = User.objects.create_user(username='harborhost', email='host@example.test', user_type='host')
        for title, hotel, city, price, rating, active in (
            ('Loft', 'Pepper Lane', 'Kochi', '4100.00', '4.8', True),
            ('King Suite', 'Pepper Lane', 'Kochi', '5200.00', '4.5', True),
            ('Courtyard', 'Quayside', 'Kochi', '4300.50', '4.6', True),
            ('Garden', 'Quiet House', 'Munnar', '3999.00', '4.0', True),
            ('Studio', 'Hidden Property', 'Kodaikanal', '3800.00', '4.9', False),
        ):
            Room.objects.create(host=host, title=title, hotel=hotel, city=city, price=price,
                                rating=rating, active=active, description='A room.')

    def test_suggests_public_cities_and_unique_properties_after_two_characters(self):
        path = '/api/rooms/suggestions/'
        self.assertEqual(self.client.get(path, {'q': 'K'}).data, [])
        self.assertEqual(self.client.get(path, {'q': ' ko '}).data,
                         [{'label': 'Kochi', 'kind': 'destination', 'city': 'Kochi'}])
        self.assertEqual(self.client.get(path, {'q': 'PE'}).data,
                         [{'label': 'Pepper Lane', 'kind': 'property', 'city': 'Kochi'}])
        self.assertEqual(self.client.get(path, {'q': 'Hidden'}).data, [])

    def test_combines_search_price_rating_and_sorting(self):
        result = self.client.get('/api/rooms/', {'search': 'KOCHI', 'min_price': '4100',
                                               'max_price': '4800.50', 'min_rating': '4.5',
                                               'ordering': '-price'})
        self.assertEqual(result.status_code, 200)
        self.assertEqual([room['title'] for room in result.data['results']], ['Courtyard', 'Loft'])
        invalid = self.client.get('/api/rooms/', {'min_price': '4800.50', 'max_price': '1000'})
        self.assertEqual(invalid.status_code, 400)
        self.assertIn('max_price', invalid.data)

    def test_pagination_category_filter_and_private_suites(self):
        self.assertEqual(self.client.get('/api/rooms/suites/').status_code, 401)
        host = User.objects.get(username='harborhost')
        Room.objects.filter(title='Loft').update(stay_type='resort')
        self.assertEqual(self.client.get('/api/rooms/', {'stay_type': 'resort'}).data['count'], 1)
        self.assertEqual(self.client.get('/api/rooms/', {'stay_type': 'houseboat'}).data['count'], 0)
        for number in range(3):
            Room.objects.create(host=host, title=f'Studio {number}', hotel='Example', city='Kochi',
                                description='A room.', price=1000)
        first = self.client.get('/api/rooms/').data
        second = self.client.get('/api/rooms/', {'page': 2}).data
        self.assertEqual((first['count'], len(first['results']), len(second['results'])), (7, 5, 2))

    def test_host_uploads_multiple_photos_and_removes_only_owned_room_photos(self):
        host = User.objects.get(username='harborhost')
        room = host.rooms.first()
        room_url = f'/api/rooms/{room.id}/'
        self.client.force_authenticate(host)

        def photo(name):
            image = BytesIO()
            Image.new('RGB', (8, 8)).save(image, format='PNG')
            return SimpleUploadedFile(name, image.getvalue(), content_type='image/png')

        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.client.patch(room_url, {
                'photo_uploads': [photo('first.png'), photo('second.png')],
            }, format='multipart')
            self.assertEqual(response.status_code, 200, response.data)
            self.assertEqual(len(response.data['photos']), 2)
            self.assertEqual(response.data['photo'], response.data['photos'][0]['image'])
            photos = list(room.additional_photos.all())
            self.assertTrue(all(photo.image.storage.exists(photo.image.name) for photo in photos))
            invalid = self.client.patch(room_url, {
                'photo_uploads': [photo(f'more-{index}.png') for index in range(7)],
            }, format='multipart')
            self.assertEqual(invalid.status_code, 400)
            self.assertEqual(room.additional_photos.count(), 2)

            rival = User.objects.create_user(username='rivalhost', email='rival@example.test', user_type='host')
            self.client.force_authenticate(rival)
            result = self.client.patch(room_url, {'remove_photos': [photos[0].pk]}, format='multipart')
            self.assertEqual(result.status_code, 403)

            self.client.force_authenticate(host)
            with self.captureOnCommitCallbacks(execute=True):
                result = self.client.patch(room_url, {'remove_photos': [photos[0].pk]}, format='multipart')
                self.assertEqual(result.status_code, 200, result.data)
            self.assertEqual(room.additional_photos.count(), 1)
            self.assertFalse(photos[0].image.storage.exists(photos[0].image.name))
            self.client.force_authenticate(None)
            result = self.client.get(room_url)
            self.assertEqual(result.data['photo'], result.data['photos'][0]['image'])
