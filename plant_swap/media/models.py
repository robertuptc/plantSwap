import uuid

from django.db import models

class ListingImage(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey('listings.Listing', on_delete=models.CASCADE, related_name="images")
    original_image = models.ImageField(upload_to="listings/") #TODO: update path
    thumbnail_image = models.ImageField(upload_to="listings/") #TODO: update path
    display_order = models.PositiveSmallIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # This wont allow duplicates
        constraints = [
            models.UniqueConstraint(
                fields=["listing", "display_order"],
                name="unique_display_order_per_listing"
            )
        ]
        ordering = ["display_order", "created_at"]
    
    def __str__(self):
        return f'{self.listing.plant_name} - Image {self.display_order}'