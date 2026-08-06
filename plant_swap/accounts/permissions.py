
"""
Permission classes for PlantSwap.

Two separate concerns, two separate classes (deliberately not merged):

    HasProfile       — "does this user have a profile at all?"
                        Guards the window between allauth signup and profile creation.

    IsActiveProfile  — "is this user in good standing?"
                        Blocks BANNED / DEACTIVATED users.

They are kept separate so a banned user can still reach a small set of
endpoints that require a profile but NOT active status — appeal, data export,
etc. Those views use [IsAuthenticated, HasProfile] and drop
IsActiveProfile. If the two checks were merged, those endpoints would be
unreachable and we would have to carve out exceptions, defeating the point.

The definition of "active" lives on the Profile model as `is_active_member`
(single source of truth), so the same rule is reused by the future Channels
WebSocket middleware — one rule, audited in one place, invoked per transport.
"""

from rest_framework.permissions import BasePermission

# ---------------------------------------------------------------------------
# Model property this depends on (add to accounts/models.py, shown here for ref):
#
#     class Profile(models.Model):
#         ...
#         @property
#         def is_active_member(self) -> bool:
#             """Single source of truth for 'in good standing'."""
#             return self.status == self.Status.ACTIVE
#
# Both IsActiveProfile (HTTP) and the Channels WS middleware call this.
# ---------------------------------------------------------------------------

"""
HasProfile - "auth'd but no profile" enforcement
- intended to handle the time period after allauth signup/verification and profile creation
- due to the break between auth and profile creation
- this class blocks them from every endpoint that requires a profile
- returns 403 - code "profile required" for distinguishing from a generic permission denial
so the frontend can route to profile setup screen

** does NOT check auth - pair with IsAuthenticated so anon users get a legit 401 vice 403
"""
class HasProfile(BasePermission):

    #DRF will use this as detail in 403 response body
    message = {
        "detail": "Profile required.",
        "code": "profile_required",
    }

    def has_permission(self, request, view):
        user = request.user 
        #returning true here lets IsAuthenticated produce correct 401
        if not user or not user.is_authenticated:
            return True
        
        #hasattr() raises RelatedObjectDoesNotExist internally if profile is absent and returns false
        return hasattr(user, "profile")

class IsActiveProfile(BasePermission):
    """
    Allows access only to users whose profile is in good standing (ACTIVE).
    Blocks BANNED and DEACTIVATED users. Returns 403 with code
    "account_suspended" so the frontend can show a suspension screen rather
    than a generic error.

    Composition — this class is deliberately permissive about cases that other
    classes own, so the stack [IsAuthenticated, HasProfile, IsActiveProfile]
    produces the correct, specific failure at each layer:
        anonymous            -> returns True here; IsAuthenticated -> 401
        authed, no profile   -> returns True here; HasProfile      -> 403 profile_required
        authed, banned       -> returns False here                -> 403 account_suspended
        authed, active       -> all pass
    It only ever fails a request that HAS a profile which is NOT active.
    Everything else it defers to the class whose job that is.
    """

    message = {
        "detail": "Account suspended.",
        "code": "account_suspended",
    }

    def has_permission(self, request, view):
        user = request.user

        # Anonymous -> IsAuthenticated's job.
        if not user or not user.is_authenticated:
            return True

        # No profile -> HasProfile's job. getattr avoids the RelatedObjectDoesNotExist
        # raise; None means "no profile", which we defer rather than treat as banned.
        profile = getattr(user, "profile", None)
        if profile is None:
            return True

        # The one thing this class actually decides.
        return profile.is_active_member

"""
IsProfileOwner - object-level permission - requesting user must be the owner
- assumed object has an 'owner' field pointing at profile
- use alngside HasProfile as this class assumes request.user.profile exists
- intended view usage: permission_classes = [IsAuthenticated, HasProfile, IsProfileOwner]

*** IMPORTANT - object level permissions only run when the view calls self.check_object_permissions(request, obj)
generic views (RetrieveUpdateDestroyAPIView, ModelViewSet, etc.) get it automatically with built in get_object()
Plain APIView does not, you must call it after fetching the obj
example --> self.check_object_permissions(request, listing)
"""
class IsProfileOwner(BasePermission):

    message = "You do not have permission to modify this object."

    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.profile.id