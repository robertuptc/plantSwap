import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Listing(models.Model):

    class ListingType(models.TextChoices):
        PLANT = 'PLANT', 'Plant'
        CUTTING = 'CUTTING', 'Cutting'
        SEEDS = 'SEEDS', 'Seeds'

    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        PENDING = 'PENDING', 'Pending'
        CLOSED = 'CLOSED', 'Closed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # TODO: replace with ForeignKey(Profile) once accounts app models exist
    owner = models.CharField(max_length=50)

    plant_name = models.CharField(max_length=150)
    listing_type = models.CharField(max_length=20, choices=ListingType.choices)

    # Set only when the user selects a prepopulated match from the species
    # API. Null = custom/hand-typed name, no API match selected. See clean()
    # below — once set, plant_name is locked until this is explicitly cleared.
    species_external_id = models.IntegerField(null=True, blank=True)

    description = models.TextField(blank=False)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.AVAILABLE
    )

    # Copied from the owner's profile at creation time, not a live join —
    # county-wide scope, so ZIP is the location unit. Centroid lookup for
    # radius search lives in a separate ZipCode reference table, not here.
    zip_code = models.CharField(max_length=10)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['owner', 'status']),
        ]

    def clean(self):
        super().clean()
        if self.pk:
            original = Listing.objects.filter(pk=self.pk).first()
            if (
                original
                and original.species_external_id
                and self.species_external_id == original.species_external_id
                and self.plant_name != original.plant_name
            ):
                raise ValidationError(
                    "plant_name can't be changed while species_external_id is "
                    "set. Clear species_external_id first to switch to a "
                    "custom name."
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.owner} | {self.plant_name} | {self.status}'