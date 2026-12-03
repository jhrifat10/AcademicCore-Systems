from rest_framework import serializers

from .models import User


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "bio",
            "role",
            "email_fee_notifications",
            "attendance_summary_notifications",
            "sms_notifications",
        )
        read_only_fields = ("id", "email", "full_name", "role")
