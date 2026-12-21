import logging

from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from clubs.world_reset import reset_and_regenerate_world

logger = logging.getLogger(__name__)


class ResetWorldAPI(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAdminUser]

    def post(self, request, format=None):
        if request.data.get("confirmation") != "RESET WORLD":
            return Response(
                {"message": 'Confirmation must be exactly "RESET WORLD".'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            counts = reset_and_regenerate_world()
        except Exception:
            logger.exception("Full football-world reset failed")
            return Response(
                {
                    "message": (
                        "The reset failed. The database transaction was rolled "
                        "back; check the backend logs for details."
                    )
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "message": "Football world reset and regenerated successfully.",
                "counts": counts,
            },
            status=status.HTTP_200_OK,
        )


reset_world_api = ResetWorldAPI.as_view()
