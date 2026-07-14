from rest_framework import serializers
from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = Profile
        fields = [
            'id',
            'username',
            'zip_code',
            'avatar',
            'status',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'status',
            'created_at',
        ]

    def validate_username(self, value):
        # Normalize before checking — so "PlantMike" and "plantmike"
        # are correctly seen as the same username.
        value = value.lower()

        # On PATCH, exclude the current user's own profile from the
        # uniqueness check — otherwise updating any other field would
        # fail because their own username already exists in the DB.
        instance = self.instance
        qs = Profile.objects.filter(username=value)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This username is already taken.")

        return value

    def validate_zip_code(self, value):
        # Basic format check — 5 digits or ZIP+4 format (e.g. 90210 or 90210-1234)
        import re
        if not re.match(r'^\d{5}(-\d{4})?$', value):
            raise serializers.ValidationError("Enter a valid ZIP code.")
        return value