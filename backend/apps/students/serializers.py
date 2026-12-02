from rest_framework import serializers
from apps.accounts.models import User
from .models import Student

class StudentSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True, default="")
    class Meta:
        model = Student
        fields = ("id", "user", "user_email", "full_name", "admission_number", "date_of_birth", "gender", "guardian_name", "guardian_phone", "address", "admission_date", "status", "created_at", "updated_at")
        read_only_fields = ("id", "user_email", "full_name", "created_at", "updated_at")
        extra_kwargs = {"user": {"required": False, "allow_null": True}}
    def validate_user(self, user):
        if user is None:
            return user
        if not user.is_active:
            raise serializers.ValidationError("The linked user account is inactive.")
        if not user.is_superuser and user.role != User.Role.STUDENT:
            raise serializers.ValidationError("The linked account must have the Student role.")
        return user
