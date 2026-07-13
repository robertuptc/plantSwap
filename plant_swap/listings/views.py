from rest_framework import generics
from .models import Listing
from .serializers import ListingListSerializer, ListingDetailsSerializer, ListingCreateSerializer, ListingUpdateSerializer

# GET /listings/
class ListingListView(generics.ListAPIView):
    queryset = Listing.objects.all()
    # queryset = Listing.objects.filter(status=Listing.Status.AVAILABLE)
    serializer_class = ListingListSerializer
    
    # TODO: To be implemented when access to user is available
    # def get_queryset(self):

# GET /listings/{id}/
class ListingDetailView(generics.RetrieveAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingDetailsSerializer

# POST /listings/
class ListingCreateView(generics.CreateAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingCreateSerializer

    # TODO: To be impemented when access to user is avaliable
    # This method allows to populate fields to come form the request context(they are implicit), rather than the request body (the form)
    # def perform_create(self, serializer):
    #     serializer.save(
    #         owner = self.request.user.profile, # needs to be formatted appropriate
    #         zipcode = self.request.user.zipcode,
    #     )

# PATCH /listings/{id}/
class ListingUpdateView(generics.UpdateAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingUpdateSerializer

# GET /listings/mine/
class MyListingsView(generics.ListAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingListSerializer
    
    def get_queryset(self):
        """
        Return only the authenticated user's listings
        
        TODO:
        Replace with:
        return Listings.objects.filter(owner=self.request.user.profile)
        """
        
        return Listing.objects.none()
    