from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from rooms.models import Room, RoomPhoto, StayType
from users.models import User


class Command(BaseCommand):
    help = 'Populate a development database with sample rooms and demo accounts.'

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('Demo data requires DJANGO_DEBUG=1.')

        accounts = {}
        for username, role, password in (
            ('demo_guest', 'guest', 'Stay!Demo2026'),
            ('demo_host', 'host', 'Stay!Demo2026'),
            ('demo_admin', 'admin', 'Stay!Demo2026'),
            ('Priya', 'host', 'secret123'),
            ('Arjun', 'host', 'secret123'),
        ):
            user, created = User.objects.get_or_create(username=username, defaults={
                'email': f'{username}@example.test', 'user_type': role,
                'is_staff': role == 'admin', 'is_superuser': role == 'admin',
            })
            if created:
                user.set_password(password)
                user.save()
            elif user.email != f'{username}@example.test' or user.user_type != role:
                raise CommandError(f'The username {username} is already in use.')
            accounts[username] = user

        photos = settings.BASE_DIR / 'rooms' / 'demo_photos'
        extras = {
            'goa.jpg': 'chennai.jpg', 'jaipur.jpg': 'udaipur.jpg', 'bengaluru.jpg': 'hyderabad.jpg',
            'udaipur.jpg': 'jaipur.jpg', 'kochi.jpg': 'chennai.jpg', 'munnar.jpg': 'mysuru.jpg',
            'mysuru.jpg': 'munnar.jpg', 'chennai.jpg': 'kochi.jpg', 'hyderabad.jpg': 'bengaluru.jpg',
            'vizag.jpg': 'kochi.jpg',
        }
        stays = [
            ('Ocean View Suite', 'Casa Maris', 'Goa', '6900.00', '4.9',
             'Wake up to views of the coast in a spacious suite with a private balcony and a king bed.',
             'goa.jpg'),
            ('Courtyard King Room', 'The Pink Courtyard', 'Jaipur', '5200.00', '4.8',
             'A quiet king room overlooking a tiled courtyard, a short ride from the old city.',
             'jaipur.jpg'),
            ('Garden Studio', 'The Fern House', 'Bengaluru', '4100.00', '4.7',
             'A bright studio with a garden outlook, a work desk, and plenty of room to unwind.',
             'bengaluru.jpg'),
            ('Lake View Room', 'Aravalli House', 'Udaipur', '6100.00', '4.6',
             'A lakeside room with a sitting area and views of the Aravalli hills.',
             'udaipur.jpg'),
            ('Heritage Balcony Room', 'Pepper Lane House', 'Kochi', '4650.00', '4.8',
             'A balcony room with cane furniture and a shaded courtyard in Fort Kochi.',
             'kochi.jpg'),
            ('Tea Valley Cabin', 'Hillmist Retreat', 'Munnar', '5800.00', '4.9',
             'A hillside cabin with a covered deck for watching the mist settle over the tea estates.',
             'munnar.jpg'),
            ('Veranda King Room', 'Jasmine Court', 'Mysuru', '3450.00', '4.6',
             'A garden-facing king room with a shared veranda for a weekend in Mysuru.',
             'mysuru.jpg'),
            ('Courtyard Studio', 'Marina Grove', 'Chennai', '4350.00', '4.5',
             'A quiet studio in Mylapore with a writing desk and a shaded courtyard.',
             'chennai.jpg'),
            ('Terrace Suite', 'Deccan Terrace', 'Hyderabad', '5150.00', '4.7',
             'A spacious suite with a sitting area and a shared terrace for evenings outdoors.',
             'hyderabad.jpg'),
            ('Bay View Room', 'Coromandel Bay House', 'Visakhapatnam', '4900.00', '4.8',
             'A bright room with a private balcony looking towards the Bay of Bengal.',
             'vizag.jpg'),
        ]
        for title, hotel, city, price, rating, description, photo in stays:
            room, created = Room.objects.get_or_create(host=accounts['demo_host'], title=title, hotel=hotel, defaults={
                'city': city, 'price': price, 'rating': rating, 'description': description,
            })
            self.apply_gallery(room, created, photos, photo, extras[photo], 'room', ('outlook',))
        properties = [
            ('Cardamom Ridge', 'Munnar', StayType.RESORT, 'munnar.jpg', 'Priya', 5900),
            ('Vembanad Gardens', 'Alappuzha', StayType.RESORT, 'kochi.jpg', 'Priya', 6400),
            ('Pepper Grove Lodge', 'Wayanad', StayType.RESORT, 'munnar.jpg', 'Priya', 5200),
            ('Malabar Courtyard', 'Kochi', StayType.GUESTHOUSE, 'kochi.jpg', 'Priya', 3200),
            ('Nilgiri Pines', 'Ooty', StayType.RESORT, 'munnar.jpg', 'Priya', 5500),
            ('Coral Sands', 'Puducherry', StayType.RESORT, 'chennai.jpg', 'Priya', 4900),
            ('Mylapore House', 'Chennai', StayType.HOTEL, 'chennai.jpg', 'Arjun', 3650),
            ('Palace Lane Inn', 'Mysuru', StayType.GUESTHOUSE, 'mysuru.jpg', 'Arjun', 3000),
            ('Sandalwood Residency', 'Bengaluru', StayType.HOTEL, 'bengaluru.jpg', 'Arjun', 3900),
            ('Charminar Courtyard', 'Hyderabad', StayType.HOTEL, 'hyderabad.jpg', 'Arjun', 4600),
            ('Rushikonda View', 'Visakhapatnam', StayType.RESORT, 'vizag.jpg', 'Arjun', 5700),
        ]
        for hotel, city, stay_type, photo, owner, starting_price in properties:
            for title, variant, supplement, capacity in (
                ('Classic Double Room', 'classic-double', 0, 2), ('Deluxe King Room', 'deluxe-king', 750, 2),
                ('Family Suite', 'family-suite', 1800, 4), ('Terrace Suite', 'terrace-suite', 2600, 3),
            ):
                room, created = Room.objects.get_or_create(
                    host=accounts[owner], title=title, hotel=hotel,
                    defaults={
                        'city': city, 'stay_type': stay_type, 'price': starting_price + supplement,
                        'rating': '4.5', 'capacity': capacity,
                        'description': f'A {title.lower()} at {hotel} in {city}, with Wi-Fi and a private bathroom.',
                    },
                )
                self.apply_gallery(room, created, photos, photo, extras[photo], variant, ('property', 'lounge'))
        self.stdout.write(self.style.SUCCESS('Demo accounts and sample rooms are ready.'))

    @classmethod
    def apply_gallery(cls, room, created, root, legacy_cover, legacy_extra, variant, views):
        slug = room.hotel.lower().removeprefix('the ').replace(' ', '-')
        gallery = root / 'v2' / slug
        assets = {view: (gallery / f'{view}.webp').read_bytes() for view in (variant, *views)}
        cover_name = f'{slug}-{variant}-v2'
        old_cover = cls.matches_demo_image(room.image, root / legacy_cover)
        old_cover_url = not room.image and room.image_url.startswith('https://images.unsplash.com/')
        if created or old_cover or old_cover_url:
            room.image.save(f'{cover_name}.webp', ContentFile(assets[variant]))

        photos = list(room.additional_photos.all())
        replaced = [photo for photo in photos if cls.matches_demo_image(photo.image, root / legacy_extra)]
        managed_cover = bool(room.image and Path(room.image.name).stem.startswith(cover_name))
        if not replaced and not (managed_cover and not photos):
            return
        for photo in replaced:
            photo.delete()
        remaining = len(photos) - len(replaced)
        available = 8 - bool(room.image) - remaining
        for view in views[:max(available, 0)]:
            name = f'{slug}-{variant}-{view}-v2.webp'
            photo = RoomPhoto(room=room)
            photo.image.save(name, ContentFile(assets[view]))

    @staticmethod
    def matches_demo_image(image, source):
        if not image or not Path(image.name).stem.startswith(source.stem):
            return False
        try:
            with image.storage.open(image.name, 'rb') as saved:
                return saved.read() == source.read_bytes()
        except FileNotFoundError:
            return False
