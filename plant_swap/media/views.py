from rest_framework import generics
from .models import ListingImage
from .serializers import ListingImageUploadSerializer
from django.shortcuts import get_object_or_404
# listings
from listings.models import Listing

# POST listings/{listing_id}/images/


class ListingImageUploadView(generics.CreateAPIView):
    queryset = ListingImage.objects.all()
    serializer_class = ListingImageUploadSerializer

    def get_listing(self):
        return get_object_or_404(
            Listing, 
            pk=self.kwargs["listing_id"], # getting the listing_id from URL
        )

    def get_serializer_context(self):
        context = super().get_serializer_context() #method already exists in DRF, we are extending it
        context["listing"] = self.get_listing()
        return context

    # Sends extra info to serializer to save the object
    def perform_create(self, serializer):
        serializer.save()