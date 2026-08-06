"""
accounts/signals.py

Session-kill on ban.

With HEADLESS_JWT_STATEFUL_VALIDATION_ENABLED=True, every JWT is validated
against a live allauth/Django session. Delete a user's sessions and both their
access token (fails stateful check -> 401/410) and their refresh token
(410 Gone) die on next use — no waiting for expiry.

This closes the refresh-token hole: a banned user with a still-valid refresh
token cannot mint new access tokens, because the session the refresh depends on
is gone.

Register in accounts/apps.py:

    class AccountsConfig(AppConfig):
        name = "accounts"
        def ready(self):
            from . import signals  # noqa: F401
"""

from django.contrib.sessions.models import Session
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone

from .models import Profile


@receiver(pre_save, sender=Profile)
def sync_ban_state(sender, instance, **kwargs):
    """
    Keep the User's login gate in sync with Profile.status, in both directions.

    On active -> inactive (ban / deactivate):
        1. Set user.is_active = False. Django's auth backend refuses to
           authenticate inactive users, so allauth returns its standard
           invalid-login response — a clean refusal, no custom exception,
           no 500. This is the login-refusal lever.
        2. Delete the user's sessions. With stateful JWT validation, this
           kills existing access + refresh tokens immediately. This is the
           already-logged-in lever.

    On inactive -> active (reactivation / unban):
        Set user.is_active = True so they can log in again.

    pre_save so we can compare incoming status against the stored row and act
    only on an actual transition, not on every save.
    """
    if not instance.pk:
        return  # brand-new profile, no prior state to transition from

    try:
        previous = Profile.objects.get(pk=instance.pk)
    except Profile.DoesNotExist:
        return

    was_active = previous.is_active_member
    now_active = instance.is_active_member

    if was_active == now_active:
        return  # status didn't cross the active boundary; nothing to do

    user = instance.user

    if not now_active:
        # active -> inactive: refuse future logins + kill current sessions
        if user.is_active:
            user.is_active = False
            user.save(update_fields=["is_active"])
        _kill_user_sessions(user.pk)
    else:
        # inactive -> active: restore login ability
        if not user.is_active:
            user.is_active = True
            user.save(update_fields=["is_active"])


def _kill_user_sessions(user_pk):
    """Delete all unexpired sessions belonging to one user."""
    user_id = str(user_pk)
    now = timezone.now()
    for session in Session.objects.filter(expire_date__gte=now):
        if session.get_decoded().get("_auth_user_id") == user_id:
            session.delete()


# NOTE on scale: scanning the session table works fine for a portfolio-scale
# app. At larger scale you'd switch to a cache-backed session store (Redis) and
# track session keys per user, or use allauth's own session models if available,
# to avoid a full-table scan. Flagged, not needed now.