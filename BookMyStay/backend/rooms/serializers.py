from django.db import transaction
from rest_framework import serializers

from .models import Room, RoomPhoto

MAX_ROOM_PHOTOS = 8


def validate_room_image(image):
    if image.size > 5 * 1024 * 1024 or image.image.format not in {'JPEG', 'PNG', 'WEBP'}:
        raise serializers.ValidationError('Upload a JPEG, PNG or WEBP image up to 5 MB.')
    return image


class RoomPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomPhoto
        fields = ('id', 'image')


class RoomSerializer(serializers.ModelSerializer):
    photo = serializers.SerializerMethodField()
    photos = RoomPhotoSerializer(source='additional_photos', many=True, read_only=True)
    photo_uploads = serializers.ListField(
        child=serializers.ImageField(validators=[validate_room_image]),
        max_length=MAX_ROOM_PHOTOS, write_only=True, required=False,
    )
    remove_photos = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        max_length=MAX_ROOM_PHOTOS, write_only=True, required=False,
    )
    active = serializers.BooleanField(default=True)

    class Meta:
        model = Room
        fields = ('id', 'host', 'title', 'hotel', 'city', 'description', 'price',
                  'rating', 'stay_type', 'capacity', 'image', 'image_url', 'photo', 'photos',
                  'photo_uploads', 'remove_photos', 'active')
        read_only_fields = ('host',)
        extra_kwargs = {'image': {'write_only': True}}

    def get_photo(self, room):
        image = room.image
        if not image:
            first = next(iter(room.additional_photos.all()), None)
            if first:
                image = first.image
        if not image:
            return room.image_url
        request = self.context.get('request')
        return request.build_absolute_uri(image.url) if request else image.url

    def validate_image(self, image):
        return validate_room_image(image)

    def validate_image_url(self, value):
        if value and not value.startswith(('https://', 'http://')):
            raise serializers.ValidationError('Enter an HTTP or HTTPS image URL.')
        return value

    @transaction.atomic
    def create(self, validated_data):
        uploads = validated_data.pop('photo_uploads', [])
        if validated_data.pop('remove_photos', []):
            raise serializers.ValidationError({'remove_photos': 'Create the room before removing photos.'})
        self.check_photo_count(bool(validated_data.get('image')) + len(uploads))
        room = super().create(validated_data)
        self.add_photos(room, uploads)
        return room

    @transaction.atomic
    def update(self, instance, validated_data):
        uploads = validated_data.pop('photo_uploads', [])
        remove_ids = set(validated_data.pop('remove_photos', []))
        room = Room.objects.select_for_update().get(pk=instance.pk)
        current_photos = list(room.additional_photos.all())
        if remove_ids - {photo.pk for photo in current_photos}:
            raise serializers.ValidationError({'remove_photos': 'A selected photo does not belong to this room.'})
        self.check_photo_count(
            bool(validated_data.get('image', room.image)) + len(current_photos) - len(remove_ids) + len(uploads)
        )
        room = super().update(room, validated_data)
        self.add_photos(room, uploads)
        if remove_ids:
            for photo in current_photos:
                if photo.pk in remove_ids:
                    image = photo.image
                    photo.delete()
                    transaction.on_commit(lambda image=image: image.delete(save=False), robust=True)
        return room

    @staticmethod
    def check_photo_count(count):
        if count > MAX_ROOM_PHOTOS:
            raise serializers.ValidationError({'photo_uploads': f'Each room can have up to {MAX_ROOM_PHOTOS} uploaded photos.'})

    @staticmethod
    def add_photos(room, uploads):
        created = []
        try:
            for upload in uploads:
                photo = RoomPhoto(room=room)
                photo.image.save(upload.name, upload, save=False)
                created.append(photo.image)
                photo.save()
        except Exception:
            for image in created:
                image.delete(save=False)
            raise
