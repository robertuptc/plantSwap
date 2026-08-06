from django.urls import path
from . import views

urlpatterns = [
    # POST
    path(
        "listings/<uuid:listing_id>/images/", 
        views.ListingImageUploadView.as_view(), 
        name="listing-image-upload"
    )
]