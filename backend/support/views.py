from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import SupportRequest, SupportReply
from .serializers import (
    SupportRequestSerializer,
    SupportReplySerializer,
    ContactUsSerializer,
)
from .email_service import send_contact_us_email


class SupportRequestListCreateView(
    generics.ListCreateAPIView
):

    serializer_class = SupportRequestSerializer

    authentication_classes = [
        JWTAuthentication,
    ]

    permission_classes = [
        IsAuthenticated,
    ]

    def get_queryset(self):

        return SupportRequest.objects.filter(
            user=self.request.user
        ).order_by("-created_at")

    def perform_create(self, serializer):

        serializer.save(
            user=self.request.user
        )


class SupportReplyCreateView(
    generics.CreateAPIView
):

    serializer_class = SupportReplySerializer

    authentication_classes = [
        JWTAuthentication,
    ]

    permission_classes = [
        IsAuthenticated,
    ]

    def create(self, request, *args, **kwargs):

        support_id = kwargs.get("support_id")

        try:
            support_request = SupportRequest.objects.get(
                id=support_id,
                user=request.user,
            )

        except SupportRequest.DoesNotExist:

            return Response(
                {
                    "message": (
                        "Support request not found."
                    )
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        message = request.data.get(
            "message",
            ""
        ).strip()

        if not message:

            return Response(
                {
                    "message": (
                        "Reply message is required."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(message) > 5000:

            return Response(
                {
                    "message": (
                        "Reply cannot exceed "
                        "5000 characters."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        reply = SupportReply.objects.create(
            support_request=support_request,
            user=request.user,
            message=message,
            is_admin=False,
        )

        # If the user replies after an admin response,
        # mark the ticket as in progress.
        support_request.status = "in_progress"
        support_request.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        serializer = self.get_serializer(reply)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class ContactUsView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth_otp"

    def post(self, request):
        serializer = ContactUsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        sent = send_contact_us_email(
            email=data["email"],
            title=data["title"],
            address=data["address"],
            description=data["description"],
        )
        if not sent:
            return Response(
                {"message": "Unable to send your message right now. Please try again later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {"message": "Thank you for contacting Agrivision! Your message has been sent."},
            status=status.HTTP_200_OK,
        )
