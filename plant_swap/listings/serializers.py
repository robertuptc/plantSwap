from rest_framework import serializers
from .models import Listing

# GET /listings/
class ListingListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        #TODO: need to add thumbnail/picture
        fields = ['id', 'plant_name']

# GET /listings/{id}/
class ListingDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        #TODO: add owner: id, display_name, profile_photo, rating, swap
        fields = ['id', 'plant_name', 'listing_type', 'description', 'status']

# TODO: Remove owner, zipcode when user available and possibly status?
#  POST /listings/
class ListingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        fields = [
            "owner",
            "plant_name",
            "listing_type",
            "species_external_id",
            "description",
            "zip_code",
            "status",
        ]

# PATCH /listings/{id}/
class ListingUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        fields = ['plant_name', 'listing_type', 'species_external_id', 'description', 'status']

#TODO: nested serializer. owner needs to be included here
# class OwnerSummarySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Listing
#         #TODO: add thumbnail
#         fields = ['id', 'plant_name','status']
        