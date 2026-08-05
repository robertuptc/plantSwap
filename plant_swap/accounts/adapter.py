"""
accounts/adapter.py

Custom allauth account adapter for PlantSwap.

Ban enforcement has three levers (this file covers the first two; the WS one
lives with the messaging app):

  1. Login refusal      — a banned user can't obtain a fresh token. (pre_login)
  2. Session kill on ban — existing access + refresh tokens die immediately,
                           because HEADLESS_JWT_STATEFUL_VALIDATION_ENABLED=True
                           ties every JWT to a live session. Kill the session,
                           the token is dead on next use. (signal, see signals.py)
  3. WebSocket disconnect — Channels connect middleware + force-disconnect signal.
                           NOT here; belongs with messaging.

The per-request HTTP backbone is IsActiveProfile (permissions.py). This adapter
is the cleaner-UX / defense-in-depth layer on top of it.

Wire it up in settings:
    ACCOUNT_ADAPTER = "accounts.adapter.AccountAdapter"
"""

from allauth.account.adapter import DefaultAccountAdapter
from django.core.exceptions import ValidationError


class AccountAdapter(DefaultAccountAdapter):
    """
    Login refusal for banned users is NOT done here.

    Original attempt raised ValidationError in pre_login — but allauth's
    headless login flow expects pre_login to RETURN a response, not raise,
    so a raw ValidationError bubbled up as an unhandled 500.

    Instead, ban state is mirrored onto User.is_active in accounts/signals.py.
    Django's auth backend refuses inactive users natively, so allauth returns
    its standard invalid-login response with no custom handling and no 500.

    This adapter is kept only for the optional signup-time clean_email guard.
    """

    def clean_email(self, email):
        """
        OPTIONAL / lowest priority. Signup-time guard.

        ACCOUNT_UNIQUE_EMAIL already blocks re-registration with an existing
        email, so a banned user's email is already un-reusable. This hook mainly
        lets you return a clearer message than allauth's enumeration-prevention
        silence. Kept minimal; enable if product wants an explicit signal.
        """
        email = super().clean_email(email)

        # Example explicit block (uncomment if desired):
        # banned = EmailAddress.objects.filter(
        #     email__iexact=email,
        #     user__profile__status="BANNED",
        # ).exists()
        # if banned:
        #     raise ValidationError("Registration with this email is not permitted.")

        return email