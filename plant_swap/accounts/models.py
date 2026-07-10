import uuid

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Profile(models.Model):
    """
    Extends Django's User with public-facing profile data.
    allauth owns the User record (email, password, passkeys, MFA).
    Everything here is what the app itself needs beyond that.

    Creation flow: allauth creates the User at signup, then the user is
    redirected to a "finish your profile" page. Profile is created when
    that form submits — meaning there is a window where a User exists
    without a Profile. Any view that requires a profile (posting a listing,
    messaging, etc.) should guard against this. A middleware that redirects
    profileless authenticated users to the finish-profile page is the
    recommended approach.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        DEACTIVATED = "DEACTIVATED", "Deactivated"
        BANNED = "BANNED", "Banned"

    # UUID PK — consistent with Listing; profile id will appear in public
    # API URLs so sequential integers are not appropriate.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # OneToOne to User. CASCADE is correct here: Profile should not outlive
    # its User record. In practice we never delete User rows (see deactivation
    # and ban notes below), but if we ever do, the Profile goes with it.
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    # Public-facing identity. Login is by email (allauth), so this is purely
    # a display/identity field — it lives here, not on User.
    # Stored and compared lowercase-normalized (see save() below).
    # unique=True enforces the DB-level constraint; the lowercasing in save()
    # enforces uniquness.
    username = models.CharField(max_length=50, unique=True)

    # Required. Collected at the "finish your profile" step, not at allauth
    # signup. Used as the source of truth for a listing's ZIP at creation time
    # (listings copy it in, not live-join it, so a profile ZIP change doesn't
    # retroactively shift existing listings).
    zip_code = models.CharField(max_length=10)

    # Optional. Will route through the media app for EXIF stripping and MinIO
    # storage once that app is wired up. ImageField is a placeholder for now.
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    # Account lifecycle state.
    #
    # ACTIVE     — normal operating state.
    #
    # DEACTIVATED — voluntary closure by the user. PII on the User record
    #               (email, etc.) is scrubbed/anonymized. Profile.status is
    #               set to DEACTIVATED, User.is_active = False. Listings are
    #               moved to CLOSED (not deleted). Messages are kept, attributed
    #               to "Former User" in the UI. Reversible — user can reactivate.
    #
    # BANNED      — admin action. The User and Profile records are intentionally
    #               kept intact and NOT anonymized. The email must remain on
    #               record so that re-signup attempts with the same address can
    #               be detected and blocked. User.is_active = False. Listings
    #               are moved to CLOSED. Messages are kept (the other party in
    #               a conversation should not lose their history). Not reversible
    #               via the normal flow.
    #
    # Ban enforcement on re-signup: a custom allauth adapter in the moderation
    # app subclasses DefaultAccountAdapter and overrides pre_signup() to check
    # the incoming email against BANNED profiles before allauth creates the
    # new User. This is a moderation concern, not an accounts concern, but it
    # reads Profile.status.
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Normalize username to lowercase before every save so the unique
        # constraint is case-insensitive in practice.
        self.username = self.username.lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

    class Meta:
        indexes = [
            # Used when filtering by account state (e.g. moderation queries,
            # ban-check on signup, profileless-user middleware).
            models.Index(fields=["status"]),
        ]


# ---------------------------------------------------------------------------
# NOTE: Listing.owner FK update (in listings/models.py)
# ---------------------------------------------------------------------------
# Once this migration runs, swap the Listing model's placeholder CharField:
#
#   owner = models.CharField(max_length=255)   # <-- remove this
#
# for:
#
#   owner = models.ForeignKey(
#       "accounts.Profile",
#       on_delete=models.SET_NULL,
#       null=True,
#       related_name="listings",
#   )
#
# SET_NULL is correct here. We never hard-delete User or Profile rows, but
# if we ever do clean up old anonymized accounts, listings survive as
# ownerless records rather than cascading away. The null=True is required
# for SET_NULL to work at the DB level.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# NOT ON THIS MODEL — future work
# ---------------------------------------------------------------------------
# Ratings / reviews: their own model (e.g. Rating with reviewer FK, reviewed
# FK, score, optional comment). The public profile page will display an
# aggregate, but the data lives in a separate model — likely still in the
# accounts app. Not part of the initial Profile migration.
# ---------------------------------------------------------------------------