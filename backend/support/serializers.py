from rest_framework import serializers

from .models import SupportRequest, SupportReply


class SupportReplySerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    sender = serializers.SerializerMethodField()

    class Meta:
        model = SupportReply

        fields = [
            "id",
            "username",
            "sender",
            "message",
            "is_admin",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "username",
            "sender",
            "is_admin",
            "created_at",
        ]

    def get_sender(self, obj):
        if obj.is_admin:
            return "Admin"

        return "You"


class SupportRequestSerializer(serializers.ModelSerializer):

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    replies = SupportReplySerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = SupportRequest

        fields = [
            "id",
            "username",
            "subject",
            "message",
            "admin_reply",
            "status",
            "status_display",
            "replies",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "username",
            "admin_reply",
            "status",
            "status_display",
            "replies",
            "created_at",
            "updated_at",
        ]

class ContactUsSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    title = serializers.CharField(max_length=200)
    address = serializers.CharField(max_length=300)
    description = serializers.CharField(max_length=3000)

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Title is required.")
        return cleaned

    def validate_address(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Address is required.")
        return cleaned

    def validate_description(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Description is required.")
        return cleaned
