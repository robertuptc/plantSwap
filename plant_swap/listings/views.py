from rest_framework import generics
from .models import Listing
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import HasProfile
from .serializers import ListingListSerializer, ListingDetailSerializer, ListingCreateSerializer, ListingUpdateSerializer

# GET, POST /listings/
class ListingListCreateView(generics.ListCreateAPIView):
    queryset = Listing.objects.all()
    # queryset = Listing.objects.filter(status=Listing.Status.AVAILABLE)
    
    def get_serializer_class(self):
        if self.request.method == "GET":
            return ListingListSerializer
        return ListingCreateSerializer
    
    # TODO: To be implemented when access to user is available
    # def get_queryset(self):

    # TODO: To be impemented when access to user is avaliable
    # This method allows to populate fields to come form the request context(they are implicit), rather than the request body (the form)
    # def perform_create(self, serializer):
    #     serializer.save(
    #         owner = self.request.user.profile, # needs to be formatted appropriate
    #         zipcode = self.request.user.zipcode,
    #     )

# GET, PATCH /listings/{id}/
class ListingDetailUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Listing.objects.all()

    def get_serializer_class(self):
        if self.request.method == "GET":
            return ListingDetailSerializer
        return ListingUpdateSerializer

# GET /listings/mine/
class MyListingsView(generics.ListAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingListSerializer
    # permission_classes = [IsAuthenticated, HasProfile] --> added for testing, can turn back on when ready
    
    def get_queryset(self):
        """
        Return only the authenticated user's listings
        
        TODO:
        Replace with:
        return Listings.objects.filter(owner=self.request.user.profile)
        """
        
        return Listing.objects.none()