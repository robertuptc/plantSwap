from rest_framework import serializers
from .models import ListingImage
from django.db.models import Max
from PIL import Image, ImageOps
# Temporary container in RAM that acts like a file
from io import BytesIO
# It wraps the byted produces by Pillow into something Django knows how to save
from django.core.files.base import ContentFile
import uuid

# POST api/media/listings/<listing_id>/images/


class ListingImageUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingImage
        fields = ['original_image']

    # Validator for Image criteria
    def validate_original_image(self, value):
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Image must be under 5 MB.")
        return value

    def validate(self, attrs):
        listing = self.context["listing"]

        if listing.images.count() >= 5:
            raise serializers.ValidationError(
                "Only 5 pictures are allowed per listing"
            )
        return attrs

    # validated_data gets created after validate_original_image returns True
    def create(self, validated_data):
        # Extracting values passed into the serializer
        listing = self.context["listing"]
        original_image = validated_data.pop("original_image")

        base_filename = uuid.uuid4()

        # Determine the next display_order
        result = listing.images.aggregate(max_order=Max("display_order"))
        max_order = result["max_order"]

        if max_order is None:
            display_order = 1
        else:
            display_order = max_order + 1

        image = Image.open(original_image)
        image = image.convert("RGB")

        master_img_pil = image.copy()
        thumbnail_img_pil = image.copy()

        # Build optimized MASTER IMAGE
        master_img_pil.thumbnail(
            (1600, 1600),
            Image.Resampling.LANCZOS
        )

        master_io = BytesIO()  # emtpy in-memory file (RAM) where image will be stored

        master_img_pil.save(
            master_io,
            format="WEBP",
            quality=90,
            method=6
        )
        # Convert BytesIO into a Django file
        original_image = ContentFile(
            master_io.getvalue(),
            # TODO: update to unique filesnames ie. f"{uuid.uuid4()}.webp"
            name=f"{base_filename}.webp"
        )

        # Build THUMBNAIL IMAGE
        thumbnail_img_pil = ImageOps.fit(
            thumbnail_img_pil, (300, 300),
            Image.Resampling.LANCZOS
        )

        thumbnail_io = BytesIO()

        thumbnail_img_pil.save(
            thumbnail_io,
            format="WEBP",
            quality=90,
            method=6
        )

        thumbnail_image = ContentFile(
            thumbnail_io.getvalue(),
            name=f"{base_filename}_thumb.webp"
        )

        # Create object
        instance = ListingImage.objects.create(
            listing=listing,
            original_image=original_image,
            thumbnail_image=thumbnail_image,
            display_order=display_order,
        )
        return instance
