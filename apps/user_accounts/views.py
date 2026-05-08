"""User-account API views."""

from rest_framework import generics

from apps.user_accounts.models import UserAccount
from apps.user_accounts.serializers import UserAccountSerializer


class UserAccountListView(generics.ListAPIView):
    """List user accounts."""

    queryset = UserAccount.objects.select_related("person").all()
    serializer_class = UserAccountSerializer


class UserAccountDetailView(generics.RetrieveAPIView):
    """Retrieve a user account by UUID."""

    queryset = UserAccount.objects.select_related("person").all()
    serializer_class = UserAccountSerializer
