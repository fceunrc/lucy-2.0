# By Carlos Dagorret (c) - 2026
from django.core.exceptions import ValidationError
from rest_framework import status as http_status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.user_accounts.models import UserAccount


@api_view(["PATCH"])
def account_change_status(request, account_id):
    try:
        account = UserAccount.objects.get(id=account_id)
    except UserAccount.DoesNotExist:
        return Response(
            {"error": "Account not found"},
            status=http_status.HTTP_404_NOT_FOUND,
        )

    new_status = request.data.get("status")
    if not new_status:
        return Response(
            {"error": "status required"},
            status=http_status.HTTP_400_BAD_REQUEST,
        )

    try:
        account.change_status(
            new_status,
            user=request.user if request.user.is_authenticated else None,
        )
        return Response(
            {
                "id": str(account.id),
                "service": account.service,
                "status": account.status,
                "message": f"Status changed to {new_status}",
            },
            status=http_status.HTTP_200_OK,
        )
    except ValidationError as exc:
        return Response(
            {"error": str(exc)},
            status=http_status.HTTP_400_BAD_REQUEST,
        )
